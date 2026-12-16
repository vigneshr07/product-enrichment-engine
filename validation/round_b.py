"""Phase 5 Round B (D90): the same products, pages found by blocking plus a matching score.

Per product:
  1. text: the model reads the title (and the description, monitors only), as in Round A
  2. search: the saved Round A results when they exist (short titles, monitors: 0 credits);
     new titles (D89) are searched once: 20 results; if none is on the brand's own site, the
     brand's site is looked up (saved searches first) and the query run on that site only
  3. blocking (enrichment/matching.keep_result): brand plus half our identity words, or a real code
  4. download up to MAX_DOWNLOADS by rank (brand site, spec pages and PDFs, the rest); blocked
     sites skipped for the run; stop early on a brand-site page that is a strong match and useful
  5. matching (enrichment/matching.score) and useful (2 of our fields); a page passes at PASS
  6. nothing passed: the loose search (new titles: the full title without "specifications";
     otherwise the saved loose results, never a new search), then steps 3 to 5 again
  7. the passing page with the highest score x source trust is read by the model, cut to its
     densest spec part (16,384-token window); values from a page that is not the brand's own
     site, or that matched below STRONG, are capped at medium

Monitors (D86) keep their descriptions, the built-in settings and the Icecat copy check.
Outputs under data/validation/ (local): round_b_<tag>_<category>.csv, round_b_pages.csv (one row
per page looked at, with its score and why), round_b_log.csv (one row per product).

Run:  uv run python validation/round_b.py --tag long --titles long --products T1 T2 --max-credits 10
      --titles short: the Round A titles and saved searches (validation/products_short_titles.csv)
"""

import argparse
import csv
import hashlib
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))

import round_a as ra  # noqa: E402

DATA = ra.DATA
PAGES = ra.PAGES
RAW_A = ra.RAW                                   # Round A searches (short titles, monitors)
RAW_LONG = DATA / "tavily_results_long.jsonl"    # new searches for the full seller titles (D89)
PAGES_LOG = DATA / "round_b_pages.csv"
LOG = DATA / "round_b_log.csv"
STATUS_A = ra.STATUS
SHORT_TITLES = HERE / "products_short_titles.csv"

PASS = 0.55    # set on 116 labeled dev monitor pages (validation/tune_pass_mark.py): 64 accepted, 1 wrong
STRONG = 0.8   # below this, values are capped at medium (they go to review)
MAX_DOWNLOADS = 5
RESULTS = 20
OFFLINE = False   # --offline (D92): saved searches and saved pages only, no network
ANSWERS = DATA / "answer_cache.jsonl"   # model answers by prompt, so fix runs need no model call


class CachedAsk:
    """llm.ask with a cache keyed by model and prompt (temperature 0, so the same prompt gives
    the same answer). Fixes that only change checks re-use every answer; a new page or prompt
    asks the model."""

    def __init__(self, ask, model):
        self.ask, self.model, self.saved, self.hits, self.calls = ask, model, {}, 0, 0
        if ANSWERS.exists():
            for line in ANSWERS.open():
                r = json.loads(line)
                self.saved[r["key"]] = r["result"]

    def __call__(self, prompt):
        key = hashlib.sha256(f"{self.model}\n{prompt}".encode()).hexdigest()
        if key in self.saved:
            self.hits += 1
            return self.saved[key]
        self.calls += 1
        result = self.ask(prompt)
        self.saved[key] = result
        with ANSWERS.open("a") as f:
            f.write(json.dumps({"key": key, "result": result}, ensure_ascii=False) + "\n")
        return result

PAGE_FIELDS = ["tag", "product_id", "query_type", "url", "kind", "file", "http", "result", "score",
               "recall", "precision", "useful", "why"]
LOG_FIELDS = ["tag", "product_id", "credits", "results", "kept", "downloads", "passing", "found_by",
              "chosen", "kind", "score", "why", "seconds"]


def append(path, fields, row):
    new = not path.exists()
    with path.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if new:
            writer.writeheader()
        writer.writerow(row)


def saved_results(raw, pid, query_type):
    """All saved results of one product and query type, all kinds (open, manufacturer), in order."""
    if not raw.exists():
        return None
    found = [json.loads(line) for line in raw.open()]
    rows = [r for r in found if r["product_id"] == pid and r["query_type"] == query_type]
    if not rows:
        return None
    return [res for r in rows for res in r["results"]]


def log_raw(raw, pid, query_type, kind, query, results):
    with raw.open("a") as f:
        f.write(json.dumps({"product_id": pid, "query_type": query_type, "kind": kind, "query": query,
                            "results": [{"url": r.get("url"), "title": r.get("title"),
                                         "score": r.get("score"), "content": r.get("content") or ""}
                                        for r in results]}, ensure_ascii=False) + "\n")


def official_site(brand, credits, key, context):
    """The brand's own domain, checked with the exact rule; saved "official website" searches first."""
    from enrichment import matching as mt
    from enrichment import page_search as ps
    from urllib.parse import urlparse
    for raw in (RAW_A, RAW_LONG):
        if raw.exists():
            for line in raw.open():
                r = json.loads(line)
                if r["product_id"] == brand and r["query_type"] == "official":
                    hit = next((x["url"] for x in r["results"] if mt.brand_site(x["url"], brand)), "")
                    return ps.root(urlparse(hit).hostname or "") if hit else ""
    if credits.used >= credits.cap:
        return ""
    query = f"{brand} official website"
    results = ps.search(query, key, context, None, RESULTS)
    credits.used += 1
    log_raw(RAW_LONG, brand, "official", "official", query, results)
    hit = next((x["url"] for x in results if mt.brand_site(x["url"], brand)), "")
    return ps.root(urlparse(hit).hostname or "") if hit else ""


def query_for(row, query_type):
    from enrichment import page_search as ps
    if query_type == "first":
        return ps.first_query(row)
    name = row["name"].strip()   # loose (D89, VR): the full seller title, without "specifications"
    return name if row["brand"].lower() in name.lower() else f"{row['brand']} {name}"


def results_for(row, query_type, mode, credits, key, context):
    """(results, credits used). Saved results first; new searches only for new titles."""
    from enrichment import matching as mt
    from enrichment import page_search as ps
    pid = row["product_id"]
    raw = RAW_LONG if mode == "long" else RAW_A
    saved = saved_results(raw, pid, query_type)
    if saved is not None:
        return saved, 0
    if mode != "long":
        return [], 0   # never pay for a search on the old titles
    if credits.used >= credits.cap:
        print(f"  credit cap {credits.cap} reached: {query_type} search not made")
        return [], 0
    before = credits.used
    query = query_for(row, query_type)
    results = ps.search(query, key, context, None, RESULTS)
    credits.used += 1
    log_raw(raw, pid, query_type, "open", query, results)
    if not any(mt.brand_site(r["url"], row["brand"]) for r in results):
        domain = official_site(row["brand"], credits, key, context)
        if domain and credits.used < credits.cap:
            more = ps.search(query, key, context, [domain], RESULTS)
            credits.used += 1
            log_raw(raw, pid, query_type, "manufacturer", query, more)
            results = results + more
    print(f"  search {query_type}: {len(results)} results   query: {query}")
    return results, credits.used - before


def candidates(row, results):
    from enrichment import matching as mt
    from enrichment.page_search import off_limits
    out, seen = [], set()
    for r in results:
        url = r.get("url") or ""
        if not url or url in seen or off_limits(url):
            continue
        seen.add(url)
        kept, why = mt.keep_result(row, r)
        if kept:
            kind = mt.kind_of_source(url, row["brand"])
            out.append({"url": url, "kind": kind, "why": why})
    rank = {"brand site": 0, "spec page": 1, "other": 2}
    return sorted(out, key=lambda c: rank[c["kind"]])   # stable: search order within a rank


class Pages:
    """Pages already downloaded (Round A or B), and sites that refused us."""

    def __init__(self):
        self.files, self.http, self.skip = {}, {}, set()
        for path in (STATUS_A, DATA / "round_b_status.csv"):
            if path.exists():
                for r in csv.DictReader(path.open()):
                    if r.get("file"):
                        self.files[r["url"]] = r["file"]
                    self.http[r["url"]] = r.get("http", "")
                    if str(r.get("http")) in {"401", "403", "429"} or str(r.get("result", "")).startswith("blocked"):
                        self.skip.add(self.host(r["url"]))

    @staticmethod
    def host(url):
        from urllib.parse import urlparse
        return urlparse(url).hostname or ""

    def get(self, pid, url, context):
        """(body or None, http, fetched_now)."""
        from enrichment.library_fetch import fetch
        if url in self.files and (PAGES / self.files[url]).exists():
            return (PAGES / self.files[url]).read_bytes(), self.http.get(url, "200"), False
        # a blocked site is skipped before the offline check, so an offline rerun spends its
        # download tries like the online run did (found 2026-12-16: skullcandy.com's unsaved
        # pages used all 5 tries offline, and the saved quill.com page was never reached)
        if self.host(url) in self.skip:
            return None, "skipped: site blocked earlier", False
        if OFFLINE:
            return None, "offline: not saved", False
        http, _, body = fetch(url, context)
        time.sleep(2)
        name = ""
        if body:
            name = f"{pid}__{hashlib.sha1(url.encode()).hexdigest()[:10]}.{'pdf' if body[:5] == b'%PDF-' else 'html'}"
            (PAGES / name).write_bytes(body)
            self.files[url] = name
        elif str(http) in {"401", "403", "429"} or "timed out" in str(http):
            self.skip.add(self.host(url))
        self.http[url] = http
        append(DATA / "round_b_status.csv", ["product_id", "url", "file", "http", "result"],
               {"product_id": pid, "url": url, "file": name, "http": http,
                "result": "" if body else ("blocked" if self.host(url) in self.skip else f"no content ({http})")})
        return (body or None), http, True


def look(row, cands, pages, context, icecat, tag, query_type):
    """Steps 4 and 5 for one list of candidates. Returns (passing pages, downloads)."""
    from enrichment import matching as mt
    from enrichment import page_checks as pc
    from enrichment.page_verify import parts
    passing, downloads = [], 0
    for c in cands:
        if downloads >= MAX_DOWNLOADS:
            break
        body, http, _ = pages.get(row["product_id"], c["url"], context)
        rec = {"tag": tag, "product_id": row["product_id"], "query_type": query_type, "url": c["url"],
               "kind": c["kind"], "file": pages.files.get(c["url"], ""), "http": http}
        if str(http).startswith("skipped"):
            append(PAGES_LOG, PAGE_FIELDS, {**rec, "result": "skipped: site blocked earlier"})
            continue
        downloads += 1
        if not body:
            append(PAGES_LOG, PAGE_FIELDS, {**rec, "result": f"no content ({http})"})
            continue
        head, text = parts(body)
        is_pdf = body[:5] == b"%PDF-"
        if pc.is_bot_check(head, text):
            pages.skip.add(pages.host(c["url"]))
            append(PAGES_LOG, PAGE_FIELDS, {**rec, "result": "blocked: bot check"})
            continue
        if pc.is_search_results(head):
            append(PAGES_LOG, PAGE_FIELDS, {**rec, "result": "rejected: search results"})
            continue
        if c["kind"] != "brand site" and pc.is_review_page(head, c["url"]):
            append(PAGES_LOG, PAGE_FIELDS, {**rec, "result": "rejected: review or blog"})
            continue
        if icecat is not None and pc.icecat_copy_score(text, icecat) >= pc.COPY_THRESHOLD:
            append(PAGES_LOG, PAGE_FIELDS, {**rec, "result": "rejected: Icecat copy"})
            continue
        from enrichment import fixes
        if fixes.on("one_product") and (why_not := mt.not_one_product(head, c["url"])):
            append(PAGES_LOG, PAGE_FIELDS, {**rec, "result": f"rejected: {why_not}"})
            continue
        s = mt.score(row, head, text, c["url"], is_pdf)
        ok, hits = mt.useful(text)
        result = "pass" if s["score"] >= PASS and ok else ("not useful" if s["score"] >= PASS else "low score")
        append(PAGES_LOG, PAGE_FIELDS, {**rec, "result": result, "score": s["score"], "recall": s["recall"],
                                        "precision": s["precision"], "useful": hits, "why": s["why"]})
        if result == "pass":
            passing.append({**c, "score": s["score"], "why": s["why"], "text": text, "file": rec["file"],
                            "recall": s["recall"], "precision": s["precision"]})
            if c["kind"] == "brand site" and s["score"] >= STRONG:
                break   # a clear brand-site match: no need to look further
    return passing, downloads


def read_best(row, text_out, best, run_info, ask):
    from enrichment import page_tier as pt
    from enrichment import matching as mt
    from enrichment.confidence import add_levels
    from enrichment.extract import process_row
    if best is None:
        return add_levels(pt.flag(text_out, ["page: none passed"]))
    note = f"page: {best['kind']} score {best['score']}: {best['url']}"
    page_row = {"product_id": row["product_id"], "brand": row["brand"], "model_number": row["model_number"],
                "page": mt.spec_window(best["text"])}
    page_out = process_row(page_row, ask, run_info)
    if page_out["overall_status"] == "error":
        out = add_levels(pt.flag(text_out, [note, f"page error: {page_out['error']}"]))
        out["needs_review"] = "true"
        return out
    out = add_levels(pt.flag(pt.merge(text_out, page_out), [note]), page_found=True)
    from enrichment import fixes
    weak_half = fixes.on("variant_cap") and min(best.get("recall", 1), best.get("precision", 1)) < STRONG
    if best["kind"] != "brand site" or best["score"] < STRONG or weak_half:
        # D92 finding 4: both halves must be strong for high; one perfect half no longer
        # carries a missing "Club" or an extra "with doors"
        pt.cap_other_source(out, page_out)   # high -> medium for values from this page
    if fixes.on("say_no") and best["kind"] == "brand site" and best["score"] >= STRONG:
        say_no(out, page_row["page"])
    return out


def say_no(out, page_text):
    """D92 finding 15: a yes/no field that the brand's own full spec page never mentions is "no"
    (pages say "noise cancelling" when there is some, rarely "no noise cancelling"). Medium at
    most: it is read from silence, not from a quote."""
    import re
    from enrichment import matching as mt
    from enrichment.category import CATEGORY
    full, _ = mt.useful(page_text, 3)
    if not full:
        return
    for name, field in CATEGORY.fields.items():
        values = {v["value"]: v["pattern"] for v in field.get("values", [])}
        if set(values) != {"yes", "no"} or out.get(f"{name}_value"):
            continue
        if re.search(values["yes"], page_text or "", re.I) or re.search(values["no"], page_text or "", re.I):
            continue   # the page talks about it: only a quote may fill it
        out.update({f"{name}_value": "no", f"{name}_status": "found", f"{name}_source": "page",
                    f"{name}_evidence": "(not mentioned on the brand's full spec page)",
                    f"{name}_confidence": "medium",
                    f"{name}_reason": "no: not mentioned on the brand's full spec page (D92)"})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--products", nargs="+", required=True)
    parser.add_argument("--titles", choices=["short", "long"], required=True)
    parser.add_argument("--tag", required=True, help="names the output, e.g. short or long")
    parser.add_argument("--max-credits", type=int, default=0)
    parser.add_argument("--offline", action="store_true", help="saved searches and pages only (D92)")
    parser.add_argument("--fixes", default="", help="D92 switches: all, or a comma list (default: none)")
    parser.add_argument("--model", default="", help="D92 finding 16: another Ollama model, e.g. qwen3:8b-q4_K_M")
    args = parser.parse_args()
    import os
    os.environ["ENRICH_FIXES"] = args.fixes   # read by enrichment/fixes.py at import
    global OFFLINE
    OFFLINE = args.offline
    if args.titles == "short":
        ra.PRODUCTS = SHORT_TITLES
    rows = ra.products(args.products)
    category = rows[0]["category"]
    ra.use_category(category)

    from enrichment import llm, page_checks
    from enrichment.confidence import add_levels, review_by_level
    from enrichment.extract import process_row
    from enrichment.library_fetch import ssl_context
    from enrichment.page_search import api_key
    from enrichment.prompt import PROMPT_VERSION
    from enrichment.run import random_review, write_rows

    if args.model:
        llm.use_model(args.model)
    llm.CONTEXT_TOKENS = 16384   # long pages (D90)
    out_path = DATA / f"round_b_{args.tag}_{category}.csv"
    done = {r["product_id"] for r in csv.DictReader(out_path.open())} if out_path.exists() else set()
    key, context, credits = api_key(), ssl_context(), ra.Credits(args.max_credits)
    pages = Pages()
    from enrichment import matching as mt
    # word rarity from the same set only: the fresh products (ids "N...", D92 rerun) never change
    # the scores of the old 30 and the 10 test monitors, so the regression check stays clean
    fresh = {r["product_id"].startswith("N") for r in rows}
    if len(fresh) != 1:
        raise SystemExit("give fresh (N...) and old products in separate runs")
    fresh = fresh.pop()
    ids = {r["product_id"] for r in rows} | {r["product_id"] for r in csv.DictReader(ra.PRODUCTS.open())
                                              if r["category"] == category and r["product_id"].startswith("N") == fresh}
    titles = [x.get("title") or "" for raw in (RAW_A, RAW_LONG) if raw.exists()
              for line in raw.open() for r in [json.loads(line)] if r["product_id"] in ids for x in r["results"]]
    mt.use_corpus(titles)   # word rarity from this category's search-result titles
    print(f"word rarity from {len(titles)} search-result titles")
    ask = CachedAsk(llm.ask, llm.model_id())
    run_info = {"run_id": f"round-b-{args.tag}", "model": llm.model_id(), "prompt_version": PROMPT_VERSION}
    page_info = {**run_info, "prompt_version": PROMPT_VERSION + "-page"}

    for row in rows:
        pid = row["product_id"]
        if pid in done:
            print(f"{pid}: already done, skipped")
            continue
        print(f"{pid} {row['name']}")
        start = time.monotonic()
        icecat_id = ra.icecat_id(row)   # "" for the fresh monitors: no Icecat copy to check against
        icecat = page_checks.load_icecat(icecat_id) if icecat_id else None
        text_out = review_by_level(add_levels(process_row(row, ask, run_info)))
        used, n_results, n_kept, n_down, passing, found_by = 0, 0, 0, 0, [], "-"
        for query_type in ("first", "loose"):
            results, c = results_for(row, query_type, args.titles, credits, key, context)
            used += c
            cands = candidates(row, results)
            n_results, n_kept = n_results + len(results), n_kept + len(cands)
            found, d = look(row, cands, pages, context, icecat, args.tag, query_type)
            n_down += d
            if found:
                passing, found_by = found, query_type
                break
        trust = __import__("enrichment.matching", fromlist=["TRUST"]).TRUST
        best = max(passing, key=lambda p: p["score"] * trust[p["kind"]]) if passing else None
        out = read_best(row, dict(text_out, prompt_version=page_info["prompt_version"]), best, page_info, ask)
        review_by_level(out)
        if out["overall_status"] == "done" and out["needs_review"] == "false" and random_review(pid):
            out["needs_review"] = "true"
            out["review_reason"] = "; ".join(filter(None, [out["review_reason"], "random 10%"]))
        write_rows(out_path, [out])
        log = {"tag": args.tag, "product_id": pid, "credits": used, "results": n_results, "kept": n_kept,
               "downloads": n_down, "passing": len(passing), "found_by": found_by,
               "chosen": best["url"] if best else "", "kind": best["kind"] if best else "",
               "score": best["score"] if best else "", "why": best["why"] if best else "",
               "seconds": round(time.monotonic() - start)}
        append(LOG, LOG_FIELDS, log)
        print(f"  results {n_results}, kept {n_kept}, downloads {n_down}, passing {len(passing)}, "
              f"chosen: {log['kind'] or 'none'} {log['score']} {log['chosen'][:80]}")
    print(f"credits used: {credits.used}; model calls {ask.calls}, cached answers {ask.hits}; output: {out_path}")


if __name__ == "__main__":
    main()
