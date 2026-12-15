"""Phase 4b page finder, step 2: download each candidate page once and check it.

Input:  data/page_candidates.csv (step 1 and later the search step).
Output: data/library_4b/<product_id>__<n>.<html|pdf> (local, gitignored) and
        data/library_4b_status.csv (committed: addresses and check results, no content).

Checks, in order (D64, D65):
  1. download (plain, honest client name, 30 s, 2 s apart; a block is final, D30)
  2. identity: one of the product's codes in the page head (title, h1, PDF page 1), whole
     code, and the head does not list several models (same rules as the Phase 2 library)
  3. specs: at least MIN_SPECS number-plus-unit values, else "needs browser" (JavaScript page)
  4. Icecat copy: score below COPY_THRESHOLD, else rejected
  5. sibling: a usable page whose head shows another part code or version tag of the same
     family is held, not used (VR, 2026-12-15; page_checks.sibling_sign)
A product's best page = first source in priority order (manufacturer before others), then
the most specs. New pages are kept apart from data/library/ until the one extraction run,
so the Phase 2 to 4 baseline stays as it was.

Run:  uv run python -m enrichment.page_verify
      uv run python -m enrichment.page_verify --recheck   (re-run the checks on saved pages,
                                                           no downloads)
"""

import argparse
import csv
import time
from pathlib import Path

from enrichment.library import html_parts, models_listed, name_in_head, pdf_parts
from enrichment.library_fetch import BLOCKED_CODES, fetch, ssl_context
from enrichment.page_checks import (COPY_THRESHOLD, MIN_SPECS, icecat_copy_score, load_icecat,
                                    sibling_sign, spec_count)
from enrichment.sitemaps import codes_for

CANDIDATES = Path("data/page_candidates.csv")
STATUS = Path("data/library_4b_status.csv")
OUT = Path("data/library_4b")
SOURCE_RANK = {"sitemap": 0, "manufacturer": 0, "search-manufacturer": 1, "search-other": 2}
FIELDS = ["product_id", "split", "brand", "source", "url", "file", "http", "specs",
          "copy_score", "identity", "result"]


def parts(body):
    if body[:5] == b"%PDF-":
        try:
            return pdf_parts(body)
        except Exception:
            return "", ""
    return html_parts(body.decode("utf-8", "replace"))


def check(row, body, icecat):
    """(identity, specs, copy, result) for one downloaded page."""
    head, text = parts(body)
    codes = codes_for(row)
    matched = [c for c in codes if name_in_head(c, head)]
    if not matched:
        return "no code in head", spec_count(text), "", "rejected: not our product"
    if models_listed(head):
        return f"several models: {'/'.join(models_listed(head))}", spec_count(text), "", "rejected: several models"
    specs = spec_count(text)
    if specs < MIN_SPECS:
        return f"match {matched[0]}", specs, "", "needs browser"
    copy = icecat_copy_score(text, icecat)
    if copy >= COPY_THRESHOLD:
        return f"match {matched[0]}", specs, f"{copy:.2f}", "rejected: Icecat copy"
    sibling = sibling_sign(row, head)
    if sibling:
        return f"match {matched[0]}; {sibling}", specs, f"{copy:.2f}", "held: possible sibling"
    return f"match {matched[0]}", specs, f"{copy:.2f}", "usable"


def recheck(inputs, icecat_ids):
    """Re-run the checks on pages already saved; nothing is downloaded."""
    rows = list(csv.DictReader(STATUS.open()))
    for r in rows:
        if r.get("file"):
            body = (OUT / r["file"]).read_bytes()
            identity, specs, copy, result = check(inputs[r["product_id"]], body,
                                                  load_icecat(icecat_ids[r["product_id"]]))
            if result != r["result"]:
                print(f"{r['product_id']:14} {r['result'][:22]:22} -> {result}: {identity}")
            r.update(specs=specs, copy_score=copy, identity=identity, result=result)
    with STATUS.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--recheck", action="store_true")
    args = parser.parse_args()
    inputs = {}
    for split in ("dev", "test"):
        for r in csv.DictReader(Path(f"data/golden/{split}_input.csv").open()):
            inputs[r["product_id"]] = r
    icecat_ids = {}
    for split in ("dev", "test"):
        for r in csv.DictReader(Path(f"data/golden/{split}_answers.csv").open()):
            icecat_ids[r["product_id"]] = r["icecat_id"]
    if args.recheck:
        return recheck(inputs, icecat_ids)
    done = {(r["product_id"], r["url"]): r for r in csv.DictReader(STATUS.open())} if STATUS.exists() else {}
    OUT.mkdir(parents=True, exist_ok=True)
    context = ssl_context()
    counter = {}
    for cand in csv.DictReader(CANDIDATES.open()):
        pid, url = cand["product_id"], cand["url"]
        counter[pid] = counter.get(pid, 0) + 1
        if (pid, url) in done:
            continue
        http, final_url, body = fetch(url, context)
        time.sleep(2)
        out = {k: cand[k] for k in ("product_id", "split", "brand", "source", "url")}
        if not body:
            blocked = http in BLOCKED_CODES or "timed out" in str(http)
            out.update(http=http, result="blocked" if blocked else f"no content ({http})")
        else:
            kind = "pdf" if body[:5] == b"%PDF-" else "html"
            path = OUT / f"{pid}__{counter[pid]}.{kind}"
            path.write_bytes(body)
            identity, specs, copy, result = check(inputs[pid], body, load_icecat(icecat_ids[pid]))
            out.update(file=path.name, http=http, specs=specs, copy_score=copy,
                       identity=identity, result=result)
        done[(pid, url)] = out
        with STATUS.open("w", newline="") as f:   # after every page: a stopped run loses nothing
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(done.values())
        print(f"{pid:14} {cand['brand'][:10]:10} {str(out.get('result'))[:30]:30} {url[:70]}", flush=True)

    rows = list(done.values())
    for split in ("dev", "test"):
        tried = {r["product_id"] for r in rows if r["split"] == split}
        got = {r["product_id"] for r in rows if r["split"] == split and r.get("result") == "usable"}
        print(f"{split}: {len(tried)} products tried, {len(got)} now have a usable page")


if __name__ == "__main__":
    main()
