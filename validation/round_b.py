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

Steps 3 to 5 and 7 are enrichment/steps.py, shared with the Phase 6 agent (D102); this file
only fixes their order.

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
RAW_AGENT = DATA / "tavily_results_agent.jsonl"  # searches the agent made in its own words (Phase 6)
DECISIONS = DATA / "agent_decisions.jsonl"       # the agent's model answers by conversation, so runs replay
AGENT_LOG = DATA / "agent_log.jsonl"             # every step of every product
STATUS_A = ra.STATUS
STATUS_B = DATA / "round_b_status.csv"
SHORT_TITLES = HERE / "products_short_titles.csv"
CLEAN = HERE / "products_clean.csv"              # the clean test's products (Phase 6b): never seen before the test
NEW = HERE / "products_new.csv"                  # the never-seen test's products (Phase 7, run E, D149)
RAW_HELD = DATA / "tavily_results_held.jsonl"    # searches that also carry the provider's page text (--held, D124)
OUTCOMES = DATA / "clean_outcomes.csv"           # --held: each address's first outcome, shared by the runs of a test
EXTRACTED = DATA / "tavily_extracted.jsonl"      # --extracted: page text from the provider's extract call (test only, VR 2026-12-27)
HELD = False                                     # set by --held: searches are read from and saved to RAW_HELD
CREDITS_NEEDED = {"first": 3, "loose": 2}        # the most one search can take: the open search, the brand's
#                                                  site looked up, the search on that site (loose: no lookup)

MAX_DOWNLOADS = 20         # D135 (VR): every result of the search we paid for. Before 2026-12-27: 5 (--pages 5)
EARLY_STOP = False         # D135: a strong brand page no longer ends the look. Before: True (--early-stop)
RESULTS = 20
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


class CachedChat:
    """llm.chat with a cache keyed by model and whole conversation, like CachedAsk."""

    def __init__(self, chat, model):
        self.chat, self.model, self.calls, self.hits = chat, model, 0, 0
        self.saved = {r["key"]: r["reply"] for r in map(json.loads, DECISIONS.open())} if DECISIONS.exists() else {}

    def __call__(self, messages, menu):
        key = hashlib.sha256(json.dumps([self.model, messages, menu], sort_keys=True).encode()).hexdigest()
        if key in self.saved:
            self.hits += 1
            return self.saved[key]
        self.calls += 1
        self.saved[key] = reply = self.chat(messages, menu)
        with DECISIONS.open("a") as f:
            f.write(json.dumps({"key": key, "reply": reply}, ensure_ascii=False) + "\n")
        return reply


def run_agent(row, text_out, first, searches, pages, context, icecat, tag, chat, ask, page_info):
    """One product with the model deciding (--agent). Returns (the row, its best page, pages opened,
    results worth opening, pages that passed)."""
    from enrichment import agent, steps
    from enrichment.confidence import add_levels
    from enrichment import page_tier as pt

    from enrichment import fixes

    def logged(page):
        if page is not None:
            append(PAGES_LOG, PAGE_FIELDS, {"tag": tag, "product_id": row["product_id"], "query_type": "agent",
                                            **{k: v for k, v in page.items() if k in PAGE_FIELDS}})
        return page

    def look(candidate):
        return logged(steps.check_page(row, candidate, pages, context, icecat))

    def look_copy(candidate, why):
        return logged(steps.check_copy(row, candidate, why, icecat))

    before = searches.credits.used
    product, ended, taken = agent.run_product(
        row, text_out, first, find=lambda q: searches.find(row["product_id"], q)[0], look=look,
        read=lambda page: steps.read_values(row, page, ask, page_info), ask=chat,
        refuses=lambda url: pages.refuses(row["product_id"], url),
        look_copy=look_copy if fixes.on("third_party_copy") else None)
    with AGENT_LOG.open("a") as f:
        f.write(json.dumps({"tag": tag, "decider": chat.model, "product_id": row["product_id"], "ended": ended, "pages": product.pages_used,
                            "copies": product.copies_read,
                            "searches": product.searches_used, "credits": searches.credits.used - before,
                            "missing": product.missing(), "passed_over": product.passed_over, "hidden": product.hidden,
                            "steps": taken}, ensure_ascii=False) + "\n")
    print(f"  agent: {ended}, {taken[-1]['step'] if taken else 0} steps, {product.pages_used} pages, "
          f"{product.searches_used} searches")
    passed = [page for page, _ in product.pages]
    out = product.out if passed else add_levels(pt.flag(text_out, ["page: none passed"]))
    return out, steps.best_page(passed), product.pages_used, len(product.results), passed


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
                                         "score": r.get("score"), "content": r.get("content") or "",
                                         **({"raw_content": r["raw_content"]} if r.get("raw_content") else {})}
                                        for r in results]}, ensure_ascii=False) + "\n")


def official_site(brand, credits, key, context):
    """The brand's own domain, checked with the exact rule; saved "official website" searches first."""
    from enrichment import matching as mt
    from enrichment import page_search as ps
    from urllib.parse import urlparse
    for raw in ((RAW_HELD,) if HELD else (RAW_A, RAW_LONG)):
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
    log_raw(RAW_HELD if HELD else RAW_LONG, brand, "official", "official", query, results)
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
    raw = RAW_HELD if HELD else RAW_A if mode == "short" else RAW_LONG
    saved = saved_results(raw, pid, query_type)
    if saved is not None:
        return saved, 0
    if mode == "short":
        return [], 0   # never pay for a search on the old titles
    if HELD and credits.cap - credits.used < CREDITS_NEEDED[query_type]:
        # a test set: never write a product down with a search half made or not made. Stop instead;
        # nothing is saved for this product, and the same command goes on from here with more credits
        raise SystemExit(f"stopped before the {query_type} search of {pid}: it can take {CREDITS_NEEDED[query_type]} "
                         f"credits and {credits.cap - credits.used} are left of the {credits.cap} allowed. "
                         f"Nothing is written for this product.")
    if credits.used >= credits.cap:
        print(f"  credit cap {credits.cap} reached: {query_type} search not made")
        return [], 0
    before = credits.used
    query = query_for(row, query_type)
    results = ps.search(query, key, context, None, RESULTS, HELD)
    credits.used += 1
    log_raw(raw, pid, query_type, "open", query, results)
    if not any(mt.brand_site(r["url"], row["brand"]) for r in results):
        domain = official_site(row["brand"], credits, key, context)
        if domain and credits.used < credits.cap:
            more = ps.search(query, key, context, [domain], RESULTS, HELD)
            credits.used += 1
            log_raw(raw, pid, query_type, "manufacturer", query, more)
            results = results + more
    print(f"  search {query_type}: {len(results)} results   query: {query}")
    return results, credits.used - before


def look(row, cands, pages, context, icecat, tag, query_type):
    """Steps 4 and 5 for one list of candidates. Returns (passing pages, downloads, the results we
    asked for and could not get, each with the reason in "why_not")."""
    from enrichment import steps
    passing, downloads, failures, missed = [], 0, 0, []
    for c in cands:
        if downloads >= MAX_DOWNLOADS:
            break
        page = steps.check_page(row, c, pages, context, icecat)
        append(PAGES_LOG, PAGE_FIELDS, {"tag": tag, "product_id": row["product_id"], "query_type": query_type,
                                        **{k: v for k, v in page.items() if k in PAGE_FIELDS}})
        if steps.could_not_get(page["result"]):
            missed.append({**c, "why_not": page["result"]})
        free = not steps.costs_a_page(page["result"], failures)
        failures += steps.failed(page["result"])
        if free:
            continue   # costs no download try: a site known to refuse us; with the 6b switch, a wall or a failed download
        downloads += 1
        if page["result"] == "pass":
            passing.append(page)
            from enrichment import fixes
            rich = not fixes.on("rich_stop") or int(page.get("useful") or 0) >= steps.RICH_STOP
            if EARLY_STOP and page["kind"] == "brand site" and page["score"] >= steps.STRONG and rich:
                break   # a clear brand-site match: no need to look further (6b: unless the page is thin)
    return passing, downloads, missed


def read_best(row, text_out, best, run_info, ask, others=()):
    """(the product's row, the pages read with their values). others: more passing pages to read
    as well (--read all, D111). Default: the best one only."""
    from enrichment import page_tier as pt
    from enrichment import combine, steps
    from enrichment.confidence import add_levels
    if best is None:
        return add_levels(pt.flag(text_out, ["page: none passed"])), []
    read = [(page, steps.read_values(row, page, ask, run_info)) for page in [best, *others]]
    return combine.combine_pages(text_out, read)[0], read


def read_copies(row, text_out, out, read, missed, icecat, tag, run_info, ask):
    """6b, test only (third_party_copy, D124). After our own pages, and only while a field is still
    blank: judge what the search provider holds of the results we could not get, in their order,
    and read those that pass (at most steps.COPY_PAGES). Returns (the row, the copies read).

    Our own pages are found, counted and read exactly as without the switch; copies come on top.
    """
    from enrichment import combine, steps
    from enrichment.normalize import FIELDS
    copies = []
    if all(out.get(f"{f}_value") for f in FIELDS):
        return out, copies
    for c in missed:
        if len(copies) >= steps.COPY_PAGES:
            break
        page = steps.check_copy(row, c, c["why_not"], icecat)
        if page is None:
            continue
        append(PAGES_LOG, PAGE_FIELDS, {"tag": tag, "product_id": row["product_id"], "query_type": "copy",
                                        **{k: v for k, v in page.items() if k in PAGE_FIELDS}})
        if page["result"] == "pass":
            copies.append(page)
    if copies:
        read = read + [(page, steps.read_values(row, page, ask, run_info)) for page in copies]
        out = combine.combine_pages(text_out, read)[0]
    return out, copies


def main():
    global HELD, MAX_DOWNLOADS, EARLY_STOP
    parser = argparse.ArgumentParser()
    parser.add_argument("--products", nargs="+", required=True)
    parser.add_argument("--titles", choices=["short", "long", "clean", "new"], required=True,
                        help="clean: the clean test's products (validation/products_clean.csv); "
                             "new: the never-seen test's products (validation/products_new.csv)")
    parser.add_argument("--held", action="store_true",
                        help="6b, the clean test: the runs of one test share their searches (their own file; new "
                             "ones also carry the page text the provider holds, used only with the fix "
                             "third_party_copy, test only, D124) and each address's first outcome, so every "
                             "run meets the same web")
    parser.add_argument("--pages", type=int, default=MAX_DOWNLOADS, help="fixed pipeline: pages opened per search")
    parser.add_argument("--copies", type=int, default=3, help="third party's copies read per product")
    parser.add_argument("--extracted", action="store_true", help="test only: copies from the provider's extract call first")
    parser.add_argument("--early-stop", action="store_true", help="as before D135: a strong brand page ends the look")
    parser.add_argument("--no-early-stop", action="store_true", help="a strong brand page does not end the look")
    parser.add_argument("--search-only", action="store_true",
                        help="make each product's first search and stop, so every later run starts from the same results")
    parser.add_argument("--tag", required=True, help="names the output, e.g. short or long")
    parser.add_argument("--max-credits", type=int, default=0)
    parser.add_argument("--offline", action="store_true", help="saved searches and pages only (D92)")
    parser.add_argument("--fixes", default="", help="D92 switches: all, or a comma list (default: none)")
    parser.add_argument("--model", default="", help="D92 finding 16: another Ollama model, e.g. qwen3:8b-q4_K_M")
    parser.add_argument("--read", choices=["best", "all"], default="best",
                        help="read the best passing page, or all of them and settle disagreements (D111)")
    parser.add_argument("--decider", default="", help="with --agent: another Ollama model decides, --model still reads")
    parser.add_argument("--agent", action="store_true", help="a model decides which pages and searches (Phase 6)")
    args = parser.parse_args()
    import os
    os.environ["ENRICH_FIXES"] = args.fixes   # read by enrichment/fixes.py at import
    if args.titles == "short":
        ra.PRODUCTS = SHORT_TITLES
    if args.titles == "clean":
        ra.PRODUCTS = CLEAN
    if args.titles == "new":
        ra.PRODUCTS = NEW
    HELD, MAX_DOWNLOADS, EARLY_STOP = args.held, args.pages, args.early_stop and not args.no_early_stop
    rows = ra.products(args.products)
    category = rows[0]["category"]
    ra.use_category(category)

    from enrichment import llm, page_checks, steps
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
    if args.search_only:
        for row in rows:
            results_for(row, "first", args.titles, credits, key, context)
        print(f"credits used: {credits.used}")
        return
    # --held: the runs of one test also share each address's first outcome (see steps.Pages)
    pages = steps.Pages(PAGES, [STATUS_A, STATUS_B], STATUS_B, args.offline, OUTCOMES if HELD else None)
    from enrichment import matching as mt
    # word rarity from the same set only: the fresh products (ids "N...", D92 rerun) never change
    # the scores of the old 30 and the 10 test monitors, so the regression check stays clean
    fresh = {r["product_id"].startswith("N") for r in rows}
    if len(fresh) != 1:
        raise SystemExit("give fresh (N...) and old products in separate runs")
    fresh = fresh.pop()
    ids = {r["product_id"] for r in rows} | {r["product_id"] for r in csv.DictReader(ra.PRODUCTS.open())
                                              if r["category"] == category and r["product_id"].startswith("N") == fresh}
    # --held: the first searches only. They are all made before the first run (--search-only), so every
    # run of a test weighs words the same; later searches (loose, the agent's own) would shift the
    # weights from one run to the next.
    titles = [x.get("title") or "" for raw in ((RAW_HELD,) if HELD else (RAW_A, RAW_LONG)) if raw.exists()
              for line in raw.open() for r in [json.loads(line)]
              if r["product_id"] in ids and (not HELD or r["query_type"] == "first") for x in r["results"]]
    mt.use_corpus(titles)   # word rarity from this category's search-result titles
    print(f"word rarity from {len(titles)} search-result titles")
    ask = CachedAsk(llm.ask, llm.model_id())
    decider = args.decider or llm.MODEL
    chat = CachedChat(lambda messages, menu: llm.chat(messages, menu, model=decider), llm.model_id(decider))
    searches = steps.Searches([RAW_HELD], RAW_HELD, credits, key, context, args.offline, True) if HELD else \
        steps.Searches([RAW_LONG, RAW_A, RAW_AGENT], RAW_AGENT, credits, key, context, args.offline)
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
        page_text_out = dict(text_out, prompt_version=page_info["prompt_version"])
        if args.agent:
            first, used = results_for(row, "first", args.titles, credits, key, context)
            before = credits.used
            out, best, n_down, n_kept, passing = run_agent(row, page_text_out, first, searches, pages, context,
                                                           icecat, args.tag, chat, ask, page_info)
            used, n_results, found_by = used + credits.used - before, len(first), "agent" if best else "-"
        else:
            missed = []
            for query_type in ("first", "loose"):
                results, c = results_for(row, query_type, args.titles, credits, key, context)
                used += c
                cands = steps.rank_results(row, results)
                n_results, n_kept = n_results + len(results), n_kept + len(cands)
                found, d, not_had = look(row, cands, pages, context, icecat, args.tag, query_type)
                n_down += d
                missed += [c for c in not_had if c["url"] not in {m["url"] for m in missed}]
                if found:
                    passing, found_by = found, query_type
                    break
            best = steps.best_page(passing)
            out, read = read_best(row, page_text_out, best, page_info, ask,
                                  [p for p in passing if p is not best] if args.read == "all" else ())
            from enrichment import fixes
            if fixes.on("third_party_copy"):
                if args.extracted:   # its fuller text takes the place of the saved copy where we have it
                    text = {r["url"]: r["raw_content"] for r in map(json.loads, EXTRACTED.open())} if EXTRACTED.exists() else {}
                    missed = [{**c, "held": steps.held_text({"raw_content": text.get(c["url"], "")}) or c.get("held")} for c in missed]
                steps.COPY_PAGES = args.copies
                out, copies = read_copies(row, page_text_out, out, read, missed, icecat, args.tag, page_info, ask)
                if copies and best is None:
                    best, found_by = steps.best_page(copies), "copy"
                passing = passing + copies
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
    decided = f"; decisions {chat.calls} new, {chat.hits} saved" if args.agent else ""
    print(f"credits used: {credits.used}; model calls {ask.calls}, cached answers {ask.hits}{decided}; output: {out_path}")


if __name__ == "__main__":
    main()
