"""Phase 5 (D79), Round A, throwaway: the pipeline as built, on products outside the golden set.

Opened up, nothing else changed (docs/phase5-plan.md):
  - products come from validation/products.csv, not the golden set
  - the Icecat copy check is skipped: these products have no answer key
  - the category comes from validation/categories/<name>/, made by validation/fields.py
    from a plain field list; the engine files are not touched
Per product, the same steps as the Phase 4b runs (D64 to D70):
  1. text: the model reads the title (descriptions are empty), as in Phase 1
  2. search (changed by VR, 2026-12-16, after H1 took a shop page with Sony's own pages at 7 to 9):
     one open search for 20 results (Tavily's maximum, same 1 credit); a result on the brand's
     own site (site name = brand, no typed list) is a manufacturer page and downloaded first,
     then spec pages and PDFs, then the rest. No result on the brand's site: one search for
     the brand's official site (saved per brand), then the query on that site only. A result
     is kept only if one of the product's codes is in its address, title or snippet
  3. download, staged: manufacturer first, up to 3 others; then up to 20 others (stage 2).
     The log says where the first usable page came (VR's option C, 2026-12-16): position
     0 = manufacturer, n = n-th other download; within_3 = the cap of 3 alone would find it.
     Limit: a product found only past 3 by the first search might also have been found by
     the loose search under a cap of 3; that is not tested.
  4. still no usable page: the loose search, then the staged download again
  5. page: the best usable page (or a held page as the last resort, every value "low"),
     read by the model, merged with the text answers; confidence levels and the review
     rule as in page_tier
A search is never paid for twice: results are saved and reused (Round B reuses them too).
Saved under data/validation/ (local, gitignored): raw search results, candidates, pages,
page status, the output rows (one file per category) and a log line per product.

Control (D86, VR 2026-12-16): 10 golden test monitors (ids ic-...), read from
data/golden/test_input.csv WITH their descriptions, the built-in monitor settings and the
Icecat copy check, exactly as in 4b. Only the search and download (D82, D83) differ, so a
drop against 4b on the same products points at the runner. Scored by
validation/score_monitors.py against the answer key. Do not tune anything on these 10:
they are held-out test products.

Run:  uv run python validation/round_a.py --products H1 --max-credits 4
The products of one run must be of one category (the engine reads one when it starts).
"""

import argparse
import csv
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
DATA = ROOT / "data" / "validation"
PRODUCTS = HERE / "products.csv"
GOLDEN_TEST = ROOT / "data" / "golden" / "test_input.csv"   # the 10 control monitors (D86)
GOLDEN_IDS = ROOT / "data" / "golden" / "ids.csv"            # product_id -> Icecat id (copy check)
MONITORS = ["ic-119546896", "ic-120077292", "ic-130536256", "ic-14527716", "ic-28495459",
            "ic-33273024", "ic-37632281", "ic-38023341", "ic-39284599", "ic-93475666"]   # D86 draw
RAW = DATA / "tavily_results.jsonl"
CANDIDATES = DATA / "candidates.csv"
PAGES = DATA / "pages"
STATUS = DATA / "round_a_status.csv"
LOG = DATA / "round_a_log.csv"
LOG_FIELDS = ["product_id", "credits", "candidates", "downloads", "usable", "found_by", "position",
              "within_3", "page_used",
              "text_seconds", "search_seconds", "download_seconds", "page_seconds", "total_seconds"]


def use_category(name):
    """Point the engine at validation/categories/<name> before any other engine module reads it.

    Monitors (the D86 control) keep the engine's own built-in settings and rules.
    """
    if name == "monitors":
        import enrichment.category as category
        if category.CATEGORY.name != "monitors":
            raise SystemExit("monitors run with the built-in settings: unset ENRICH_CATEGORY")
        return
    import enrichment.categories
    import enrichment.category as category
    category.CATEGORIES_DIR = HERE / "categories"
    enrichment.categories.__path__.append(str(HERE / "categories"))   # for <name>/rules.py
    category.CATEGORY = category.Category(name)


def products(ids):
    rows = {r["product_id"]: r for r in csv.DictReader(PRODUCTS.open())}
    rows.update({r["product_id"]: {**r, "category": "monitors"} for r in csv.DictReader(GOLDEN_TEST.open())
                 if r["product_id"] in MONITORS})   # only the 10 drawn: no other test product by mistake
    missing = [i for i in ids if i not in rows]
    if missing:
        raise SystemExit(f"not in {PRODUCTS.name}: {', '.join(missing)}")
    chosen = [rows[i] for i in ids]
    if len({r["category"] for r in chosen}) != 1:
        raise SystemExit("give products of one category per run")
    return chosen


class Credits:
    def __init__(self, cap):
        self.cap, self.used = cap, 0


def searched():
    """{(product_id, query kind)} already paid for, from the saved raw results."""
    if not RAW.exists():
        return set()
    return {(r["product_id"], r["query_type"]) for r in map(json.loads, RAW.open())}


RESULTS = 20   # Tavily's maximum per search, same 1 credit as 10 (docs read 2026-12-16)
BRAND_DOMAINS = DATA / "brand_domains.csv"   # official site per brand, found once by search, reused


def site_name(url):
    """'https://www.sony.co.uk/x' -> 'sony'; 'audio-technica.com' -> 'audiotechnica'."""
    from enrichment.library import squash
    from enrichment.page_search import root
    from urllib.parse import urlparse
    return squash(root(urlparse(url).hostname or "").split(".")[0])


def brand_site(url, brand):
    """The brand's own site, with no list (VR, 2026-12-16): the site name is the brand.

    Loose on endings, for sites like levi.com (Levi's) or bushfurnitureusa.com (Bush
    Furniture). A brand of 3 letters or fewer must match exactly (HON is hon.com, not honda.com).
    """
    from enrichment.library import squash
    site, name = site_name(url), squash(brand)
    if not site or not name:
        return False
    if min(len(site), len(name)) <= 3:
        return site == name
    return site.startswith(name) or name.startswith(site)


def rank(c):
    """Download order: the brand's own site, then spec pages and PDFs, then the rest (VR, 2026-12-16)."""
    url = c["url"].lower()
    if c["source"] == "search-manufacturer":
        return 0
    return 1 if url.split("?")[0].endswith(".pdf") or "spec" in url or "datasheet" in url else 2


def official_domain(brand, credits, key, context):
    """The brand's site, from one search "<brand> official website", saved per brand."""
    from enrichment import page_search as ps
    from urllib.parse import urlparse
    known = {r["brand"]: r["domain"] for r in csv.DictReader(BRAND_DOMAINS.open())} if BRAND_DOMAINS.exists() else {}
    if brand in known:
        return known[brand]
    if credits.used >= credits.cap:
        raise SystemExit(f"credit cap {credits.cap} reached; nothing more searched")
    query = f"{brand} official website"
    results = ps.search(query, key, context, None, RESULTS)
    credits.used += 1
    log_raw(brand, "official", "official", query, results)
    domain = next((ps.root(urlparse(r["url"]).hostname or "") for r in results if brand_site(r["url"], brand)), "")
    new = not BRAND_DOMAINS.exists()
    with BRAND_DOMAINS.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["brand", "domain"])
        if new:
            writer.writeheader()
        writer.writerow({"brand": brand, "domain": domain})
    print(f"  official site of {brand}: {domain or 'not found'} (1 credit)")
    return domain


def log_raw(pid, query_type, kind, query, results):
    with RAW.open("a") as f:
        f.write(json.dumps({"product_id": pid, "query_type": query_type, "kind": kind, "query": query,
                            "results": [{"url": r.get("url"), "title": r.get("title"),
                                         "score": r.get("score"), "content": r.get("content") or ""}
                                        for r in results]}, ensure_ascii=False) + "\n")


def search(row, query_type, credits, key, context):
    """One query type (first or loose) for one product; new candidates are added to the file.

    First an open search for 20 results. Results on the brand's own site count as
    manufacturer pages. If none of the 20 is on the brand's site: the brand's official site
    is looked up (once per brand) and the same query is run on that site only.
    """
    from enrichment import page_search as ps
    if (row["product_id"], query_type) in searched():
        return 0   # paid for before: the saved candidates are used
    query = ps.loose_query(row) if query_type == "loose" else ps.first_query(row)
    out, seen, used, plan = [], set(), 0, [("open", None)]
    while plan:
        kind, include = plan.pop(0)
        if credits.used >= credits.cap:
            raise SystemExit(f"credit cap {credits.cap} reached; nothing more searched")
        try:
            results = ps.search(query, key, context, include, RESULTS)
        except Exception as error:   # reported, not retried
            print(f"{row['product_id']} {kind} search failed: {error}")
            results = []
        credits.used += 1
        used += 1
        log_raw(row["product_id"], query_type, kind, query, results)
        kept = on_brand = 0
        for r in results:
            if r["url"] in seen or ps.off_limits(r["url"]):
                continue
            own = brand_site(r["url"], row["brand"])
            on_brand += own
            code = ps.matched_code(row, r)
            if not code:
                continue
            seen.add(r["url"])
            kept += 1
            out.append({"product_id": row["product_id"], "split": "validation", "brand": row["brand"],
                        "source": "search-manufacturer" if own else "search-other", "url": r["url"],
                        "matched_code": code})
        print(f"  search {query_type:5} {kind:12} {len(results):2} results, {on_brand} on the brand's site, "
              f"{kept} kept   query: {query}")
        if kind == "open" and not on_brand:
            before = credits.used
            domain = official_domain(row["brand"], credits, key, context)
            used += credits.used - before
            if domain:
                plan.append(("manufacturer", [domain]))
    existing = list(csv.DictReader(CANDIDATES.open())) if CANDIDATES.exists() else []
    known = {(r["product_id"], r["url"]) for r in existing}
    with CANDIDATES.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=ps.FIELDS)
        writer.writeheader()
        writer.writerows(existing + [r for r in out if (r["product_id"], r["url"]) not in known])
    return used


def candidates_for(pid):
    from enrichment.page_search import off_limits
    if not CANDIDATES.exists():
        return []
    found = [c for c in csv.DictReader(CANDIDATES.open()) if c["product_id"] == pid and not off_limits(c["url"])]
    return sorted(found, key=rank)   # stable: search order within each rank


def usable(done, pid):
    return any(r["product_id"] == pid and r.get("result") == "usable" for r in done.values())


def position(done, before):
    """Where the first usable page came in one search round (VR chose option C, 2026-12-16).

    0 = a manufacturer page; n = the n-th other page really downloaded in this round
    (skipped sites don't count, as in D68). None = no usable page in this round. A page at
    3 or less would also be found with the cap of 3 alone; above 3 only the stage 2 pass
    (cap 20) found it.
    """
    from enrichment.library import MANUFACTURER_SOURCES
    new = [r for k, r in done.items() if k not in before]   # this round, in download order
    for r in new:
        if r.get("result") == "usable" and r["source"] in MANUFACTURER_SOURCES:
            return 0
    others = [r for r in new if r["source"] not in MANUFACTURER_SOURCES
              and not str(r.get("result", "")).startswith("skipped") and (r.get("file") or r.get("http"))]
    return next((n for n, r in enumerate(others, 1) if r.get("result") == "usable"), None)


def icecat_id(row):
    """The Icecat id for the copy check: the control monitors only (D86); "" for the rest, fresh monitors too."""
    if row["category"] != "monitors":
        return ""
    # the fresh monitors (D92 rerun) are not in the golden set: "" (no copy check)
    return {r["product_id"]: r["icecat_id"] for r in csv.DictReader(GOLDEN_IDS.open())}.get(row["product_id"], "")


def find_page(row, credits, key, context):
    """Steps 2 to 4. Returns (credits used, seconds searching, seconds downloading, found_by, position)."""
    from enrichment import page_verify as pv
    pid, inputs, icecat_ids = row["product_id"], {row["product_id"]: row}, {row["product_id"]: icecat_id(row)}
    done = {(r["product_id"], r["url"]): r for r in csv.DictReader(STATUS.open())} if STATUS.exists() else {}
    used, search_s, download_s, found_by, pos = 0, 0.0, 0.0, "", None
    for query_type in ("first", "loose"):
        if query_type == "loose" and usable(done, pid):
            break
        t = time.monotonic()
        used += search(row, query_type, credits, key, context)
        search_s += time.monotonic() - t
        t, before = time.monotonic(), set(done)
        for fallback in (pv.FALLBACK_DOWNLOADS, 20):   # stage 1, then stage 2 (D68)
            if usable(done, pid):
                break
            pv.staged(candidates_for(pid), done, inputs, icecat_ids, context, fallback)
        download_s += time.monotonic() - t
        if usable(done, pid) and not found_by:
            found_by, pos = query_type, position(done, before)
    return used, search_s, download_s, found_by, pos


def read_page(row, text_out, run_info):
    """Step 5, as page_tier.main does it for a product with no library page."""
    from enrichment import llm, page_tier as pt
    from enrichment.confidence import add_levels
    from enrichment.extract import process_row
    from enrichment.library import MANUFACTURER_SOURCES
    pid = row["product_id"]
    best = pt.pages_4b()
    held = pt.held_4b({pid: row["brand"]}) if pid not in best else {}
    if pid not in best and pid not in held:
        return add_levels(pt.flag(text_out, ["page: no usable page"])), "none"
    r4 = best.get(pid) or held[pid]
    held_page = pid not in best
    kind = "4b held (last resort)" if held_page else "4b"
    reason = f"{kind} {r4['source']} {r4['identity']}: {r4['file']}"
    page_row = {"product_id": pid, "brand": row["brand"], "model_number": row["model_number"],
                "page": pt.page_4b_text(r4)}
    page_out = process_row(page_row, llm.ask, run_info)
    if page_out["overall_status"] == "error":
        out = add_levels(pt.flag(text_out, [f"page: {reason}", f"page error: {page_out['error']}"]))
        out["needs_review"] = "true"
        return out, f"error: {r4['url']}"
    out = add_levels(pt.flag(pt.merge(text_out, page_out), [f"page: {reason}"]), page_found=True)
    if held_page:
        pt.cap_low(out, page_out)
    elif r4["source"] not in MANUFACTURER_SOURCES:
        pt.cap_other_source(out, page_out)
    return out, f"{'held' if held_page else 'usable'} {r4['source']}: {r4['url']}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--products", nargs="+", required=True)
    parser.add_argument("--max-credits", type=int, required=True, help="stop before going over this many searches")
    args = parser.parse_args()
    rows = products(args.products)
    category = rows[0]["category"]
    use_category(category)

    from enrichment import llm, page_checks, page_tier, page_verify
    from enrichment.confidence import add_levels, review_by_level
    from enrichment.extract import process_row
    from enrichment.library_fetch import ssl_context
    from enrichment.page_search import api_key
    from enrichment.prompt import PROMPT_VERSION
    from enrichment.run import random_review, write_rows

    # The two things opened up: no answer key, so no Icecat copy check (kept for the
    # control monitors, as in 4b, D86); our own folders.
    if category != "monitors":
        page_verify.load_icecat = lambda icecat_id: None
        page_verify.icecat_copy_score = lambda text, icecat: 0.0
    assert page_checks.COPY_THRESHOLD > 0.0
    page_verify.STATUS, page_verify.OUT = STATUS, PAGES
    page_tier.STATUS_4B, page_tier.DIR_4B = STATUS, PAGES
    PAGES.mkdir(parents=True, exist_ok=True)

    out_path = DATA / f"round_a_{category}.csv"
    text_path = DATA / f"round_a_{category}_text.csv"
    done_ids = {r["product_id"] for r in csv.DictReader(out_path.open())} if out_path.exists() else set()
    key, context, credits = api_key(), ssl_context(), Credits(args.max_credits)
    run_info = {"run_id": "round-a", "model": llm.model_id(), "prompt_version": PROMPT_VERSION}
    page_info = {**run_info, "prompt_version": PROMPT_VERSION + "-page"}

    for row in rows:
        pid = row["product_id"]
        if pid in done_ids:
            print(f"{pid}: already done, skipped")
            continue
        print(f"{pid} {row['name']}")
        start = time.monotonic()
        text_out = review_by_level(add_levels(process_row(row, llm.ask, run_info)))
        write_rows(text_path, [text_out])
        text_s = time.monotonic() - start
        used, search_s, download_s, found_by, pos = find_page(row, credits, key, context)
        t = time.monotonic()
        out, page_used = read_page(row, dict(text_out, prompt_version=page_info["prompt_version"]), page_info)
        page_s = time.monotonic() - t
        review_by_level(out)
        if out["overall_status"] == "done" and out["needs_review"] == "false" and random_review(pid):
            out["needs_review"] = "true"
            out["review_reason"] = "; ".join(filter(None, [out["review_reason"], "random 10%"]))
        write_rows(out_path, [out])
        status = [r for r in csv.DictReader(STATUS.open()) if r["product_id"] == pid] if STATUS.exists() else []
        log = {"product_id": pid, "credits": used, "candidates": len(candidates_for(pid)),
               "downloads": sum(1 for r in status if r.get("file") or r.get("http")),
               "usable": sum(1 for r in status if r.get("result") == "usable"),
               "found_by": found_by or "-", "position": "-" if pos is None else pos,
               "within_3": "-" if pos is None else ("yes" if pos <= 3 else "no"), "page_used": page_used,
               "text_seconds": round(text_s), "search_seconds": round(search_s),
               "download_seconds": round(download_s), "page_seconds": round(page_s),
               "total_seconds": round(time.monotonic() - start)}
        new = not LOG.exists()
        with LOG.open("a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
            if new:
                writer.writeheader()
            writer.writerow(log)
        print("  " + ", ".join(f"{k} {v}" for k, v in log.items() if k != "product_id"))
    print(f"credits used this run: {credits.used}; output: {out_path}")


if __name__ == "__main__":
    main()
