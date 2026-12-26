"""Phase 6b: the agent's run again on exactly the pages it opened, under today's rules and switches.

  uv run python validation/replay_agent.py <category> <source tag> <new tag> <fixes: all or a comma list>

Every page the agent opened in the source run (data/validation/round_b_pages.csv, any result) is
judged again by steps.check_page from the saved file; those that pass are read (saved answers
first, the local model for a page or prompt that is new) and combined. The agent makes no new
decisions, so a change in what it is shown or in its page budget is not tested here: only what the
same pages give under other rules. Output: data/validation/round_b_<new tag>_<category>.csv.
"""
import csv
import json
import os
import sys
from pathlib import Path

cat, source, tag, fix = sys.argv[1:5]
os.environ["ENRICH_FIXES"] = fix
sys.path[:0] = [".", "validation"]
import round_a as ra  # noqa: E402
import round_b as rb  # noqa: E402

csv.field_size_limit(10 ** 9)
ids = [r["product_id"] for r in csv.DictReader(open(f"data/validation/round_b_{source}_{cat}.csv"))]
fresh = ids[0].startswith("N")
if cat == "monitors" and not fresh:
    ra.PRODUCTS = rb.SHORT_TITLES
rows = ra.products(ids)
ra.use_category(cat)
from enrichment import combine, llm, page_checks, steps  # noqa: E402
from enrichment import matching as mt, page_tier as pt  # noqa: E402
from enrichment.confidence import add_levels, review_by_level  # noqa: E402
from enrichment.extract import process_row  # noqa: E402
from enrichment.prompt import PROMPT_VERSION  # noqa: E402
from enrichment.run import random_review, write_rows  # noqa: E402

llm.CONTEXT_TOKENS = 16384
ask = rb.CachedAsk(llm.ask, llm.model_id())
info = {"run_id": f"round-b-{tag}", "model": llm.model_id(), "prompt_version": PROMPT_VERSION}
page_info = {**info, "prompt_version": PROMPT_VERSION + "-page"}
same_set = set(ids) | {r["product_id"] for r in csv.DictReader(ra.PRODUCTS.open())
                       if r["category"] == cat and r["product_id"].startswith("N") == fresh}
mt.use_corpus([x.get("title") or "" for raw in (rb.RAW_A, rb.RAW_LONG) if raw.exists() for line in raw.open()
               for r in [json.loads(line)] if r["product_id"] in same_set for x in r["results"]])
pages = steps.Pages(rb.PAGES, [rb.STATUS_A, rb.STATUS_B], rb.STATUS_B, True)
opened = [r for r in csv.DictReader(open("data/validation/round_b_pages.csv")) if r["tag"] == source]
out_path = Path(f"data/validation/round_b_{tag}_{cat}.csv")
assert not out_path.exists(), out_path
changed = []
for row in rows:
    pid = row["product_id"]
    text = review_by_level(add_levels(process_row(row, ask, info)))
    page_text = dict(text, prompt_version=page_info["prompt_version"])
    icecat_id = ra.icecat_id(row)
    icecat = page_checks.load_icecat(icecat_id) if icecat_id else None
    read, seen = [], set()
    for r in opened:
        if r["product_id"] != pid or r["url"] in seen:
            continue
        seen.add(r["url"])
        page = steps.check_page(row, {"url": r["url"], "kind": r["kind"]}, pages, None, icecat)
        if (page["result"] == "pass") != (r["result"] == "pass"):
            changed.append(f"{pid}: {r['result']} -> {page['result']}  {r['url'][:90]}")
        if page["result"] == "pass":
            read.append((page, steps.read_values(row, page, ask, page_info)))
    out = combine.combine_pages(page_text, read)[0] if read else add_levels(pt.flag(page_text, ["page: none passed"]))
    review_by_level(out)
    if out["overall_status"] == "done" and out["needs_review"] == "false" and random_review(pid):
        out["needs_review"] = "true"
        out["review_reason"] = "; ".join(filter(None, [out["review_reason"], "random 10%"]))
    write_rows(out_path, [out])
print(f"{cat} {tag}: {len(rows)} products; model calls {ask.calls}, saved answers {ask.hits}")
for line in changed:
    print("  page", line)
