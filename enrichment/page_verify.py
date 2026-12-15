"""Phase 4b page finder, step 2: download each candidate page once and check it.

Input:  data/page_candidates.csv (step 1 and later the search step).
Output: data/library_4b/<product_id>__<n>.<html|pdf> (local, gitignored) and
        data/library_4b_status.csv (committed: addresses and check results, no content).

Checks, in order (D64, D65):
  1. download (plain, honest client name, 30 s, 2 s apart; a block is final, D30)
  2. identity: one of the product's codes in the page head (title, h1, PDF page 1), whole
     code, and the head does not list several models (same rules as the Phase 2 library)
  3. specs: at least MIN_SPECS number-plus-unit values, else "needs browser" when the page
     has under NEARLY_EMPTY readable characters (likely a JavaScript page), or
     "too few specs" when it is a full page without a spec table (support page, blog, video)
  4. Icecat copy: score below COPY_THRESHOLD, else rejected
  0. bot check: a short "Verify you are human" page counts as a block, and its site is
     skipped for the rest of the run (D30, VR 2026-12-15)
     A search-results page ("1-16 of 34 results for ...") is rejected (VR, 2026-12-15),
     and so is a review, blog, forum or comparison page from a non-manufacturer site.
  5. sibling: a usable page whose head shows another part code or version tag of the same
     family is held, not used (VR, 2026-12-15; page_checks.sibling_sign)
A product's best page = first source in priority order (manufacturer before others), then
the most specs. New pages are kept apart from data/library/ until the one extraction run,
so the Phase 2 to 4 baseline stays as it was.

Run:  uv run python -m enrichment.page_verify --staged [--products ic-1 ic-2]
      uv run python -m enrichment.page_verify            (every candidate, the old way)
      uv run python -m enrichment.page_verify --recheck  (re-run the checks on saved pages,
                                                          no downloads)

Staged download, stage 1 (VR's design, 2026-12-15; fixes from Claude agreed by VR):
  per product, manufacturer candidates first, in search order; stop at the first page that
  is usable with at least FULL_SPECS specs (a thin usable page is kept, the search goes
  on through the manufacturer candidates). Held and needs-browser pages never stop it.
  No usable manufacturer page: up to FALLBACK_DOWNLOADS real downloads of other pages,
  stopping at the first usable one. A site that refused us (401, 403, 429) or timed out
  twice is skipped for the rest of the run; skipped pages don't count as downloads.
  Candidates not tried stay untried, for stage 2 (decided after stage 1's results).
"""

import argparse
import csv
import hashlib
import time
from pathlib import Path
from urllib.parse import urlparse

from enrichment.library import (html_parts, models_listed, name_in_head, other_models, pdf_parts,
                               strong_match)
from enrichment.library_fetch import BLOCKED_CODES, fetch, ssl_context
from enrichment.page_checks import (COPY_THRESHOLD, MIN_SPECS, NEARLY_EMPTY, icecat_copy_score,
                                    is_bot_check, is_review_page, is_search_results,
                                    load_icecat, sibling_sign, spec_count)
from enrichment.page_search import off_limits
from enrichment.sitemaps import codes_for

CANDIDATES = Path("data/page_candidates.csv")
STATUS = Path("data/library_4b_status.csv")
OUT = Path("data/library_4b")
SOURCE_RANK = {"sitemap": 0, "manufacturer": 0, "search-manufacturer": 1, "search-other": 2}
MANUFACTURER = {"sitemap", "manufacturer", "search-manufacturer"}
FULL_SPECS = 15            # a usable page with fewer specs is thin (D65): kept, search goes on
FALLBACK_DOWNLOADS = 3     # other pages downloaded when no manufacturer page is usable
TIMEOUTS_TO_SKIP = 2
FIELDS = ["product_id", "split", "brand", "source", "url", "file", "http", "specs",
          "copy_score", "identity", "result"]


def parts(body):
    if body[:5] == b"%PDF-":
        try:
            return pdf_parts(body)
        except Exception:
            return "", ""
    return html_parts(body.decode("utf-8", "replace"))


def check(row, body, icecat, url="", source=""):
    """(identity, specs, copy, result) for one downloaded page."""
    head, text = parts(body)
    if is_bot_check(head, text):
        return "bot check", "", "", "blocked: bot check"
    if is_search_results(head):
        return "search results", spec_count(text), "", "rejected: search results"
    if source not in MANUFACTURER and is_review_page(head, url):
        return "review, blog or comparison", spec_count(text), "", "rejected: review or blog"
    codes = codes_for(row)
    matched = [c for c in codes if name_in_head(c, head)]
    if not matched:
        return "no code in head", spec_count(text), "", "rejected: not our product"
    if models_listed(head):
        return f"several models: {'/'.join(models_listed(head))}", spec_count(text), "", "rejected: several models"
    others = other_models(row, matched, head)
    if others:
        return f"match {matched[0]}; other models: {'/'.join(others)}", spec_count(text), "", \
            "held: several models"
    specs = spec_count(text)
    if specs < MIN_SPECS:
        label = "needs browser" if len(text.strip()) < NEARLY_EMPTY else "too few specs"
        return f"match {matched[0]}", specs, "", label
    copy = icecat_copy_score(text, icecat)
    if copy >= COPY_THRESHOLD:
        return f"match {matched[0]}", specs, f"{copy:.2f}", "rejected: Icecat copy"
    if not strong_match(row, matched, head + " " + text):
        return f"match {matched[0]}; short code, part code not on page", specs, f"{copy:.2f}", \
            "held: short code"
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
                                                  load_icecat(icecat_ids[r["product_id"]]),
                                                  r["url"], r["source"])
            if result != r["result"]:
                print(f"{r['product_id']:14} {r['result'][:22]:22} -> {result}: {identity}")
            r.update(specs=specs, copy_score=copy, identity=identity, result=result)
    with STATUS.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def save(done):
    with STATUS.open("w", newline="") as f:   # after every page: a stopped run loses nothing
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(done.values())


def download(cand, n, done, inputs, icecat_ids, context):
    """Download one candidate, check it, record it. Returns the status row."""
    pid, url = cand["product_id"], cand["url"]
    http, final_url, body = fetch(url, context)
    time.sleep(2)
    out = {k: cand[k] for k in ("product_id", "split", "brand", "source", "url")}
    if not body:
        blocked = http in BLOCKED_CODES or "timed out" in str(http)
        out.update(http=http, result="blocked" if blocked else f"no content ({http})")
    else:
        kind = "pdf" if body[:5] == b"%PDF-" else "html"
        path = OUT / f"{pid}__{hashlib.sha1(url.encode()).hexdigest()[:10]}.{kind}"   # never reuses a name
        path.write_bytes(body)
        identity, specs, copy, result = check(inputs[pid], body, load_icecat(icecat_ids[pid]),
                                              url, cand["source"])
        out.update(file=path.name, http=http, specs=specs, copy_score=copy,
                   identity=identity, result=result)
    done[(pid, url)] = out
    save(done)
    print(f"{pid:14} {cand['brand'][:10]:10} {str(out.get('result'))[:30]:30} {url[:70]}", flush=True)
    return out


def host(url):
    return urlparse(url).hostname or ""


def refused(row):
    """The site said no: a refusal code, or a bot-check page sent with HTTP 200."""
    return (str(row.get("http")) in {str(c) for c in BLOCKED_CODES}
            or str(row.get("result", "")).startswith("blocked: bot check"))


def staged(candidates, done, inputs, icecat_ids, context, fallback=FALLBACK_DOWNLOADS):
    """Staged download (see the module notes). Stage 2 = the same with a higher fallback cap."""
    skip, timeouts = set(), {}

    def note(row):
        h = host(row["url"])
        if refused(row):
            skip.add(h)
        elif "timed out" in str(row.get("http")):
            timeouts[h] = timeouts.get(h, 0) + 1
            if timeouts[h] >= TIMEOUTS_TO_SKIP:
                skip.add(h)

    for row in done.values():   # blocks seen in earlier runs count too
        note(row)
    by_product = {}
    for n, cand in enumerate(candidates):
        by_product.setdefault(cand["product_id"], []).append((n + 1, cand))
    for pid, cands in by_product.items():
        found_full, found_any = False, False
        for n, cand in [c for c in cands if c[1]["source"] in MANUFACTURER]:
            row = done.get((pid, cand["url"]))
            if row is None:
                if host(cand["url"]) in skip:
                    done[(pid, cand["url"])] = {**{k: cand[k] for k in ("product_id", "split", "brand", "source", "url")},
                                                "result": "skipped: site blocked earlier"}
                    continue
                row = download(cand, n, done, inputs, icecat_ids, context)
                note(row)
            if row.get("result") == "usable":
                found_any = True
                if int(row.get("specs") or 0) >= FULL_SPECS:
                    found_full = True
                    break
        if found_any:
            continue
        downloads = 0
        for n, cand in [c for c in cands if c[1]["source"] not in MANUFACTURER]:
            if downloads >= fallback:
                break
            row = done.get((pid, cand["url"]))
            if row is None:
                if host(cand["url"]) in skip:
                    done[(pid, cand["url"])] = {**{k: cand[k] for k in ("product_id", "split", "brand", "source", "url")},
                                                "result": "skipped: site blocked earlier"}
                    continue
                row = download(cand, n, done, inputs, icecat_ids, context)
                note(row)
            elif str(row.get("result", "")).startswith("skipped"):
                continue
            downloads += 1
            if row.get("result") == "usable":
                break
    save(done)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--recheck", action="store_true")
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("--fallback", type=int, default=FALLBACK_DOWNLOADS,
                        help="other pages to try when no manufacturer page is usable (stage 2: 20, i.e. all open results)")
    parser.add_argument("--products", nargs="*")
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
    candidates = [c for c in csv.DictReader(CANDIDATES.open()) if not off_limits(c["url"])]
    if args.products:
        candidates = [c for c in candidates if c["product_id"] in set(args.products)]
    if args.staged:
        staged(candidates, done, inputs, icecat_ids, context, args.fallback)
    else:
        counter = {}
        for cand in candidates:
            pid = cand["product_id"]
            counter[pid] = counter.get(pid, 0) + 1
            if (pid, cand["url"]) not in done:
                download(cand, counter[pid], done, inputs, icecat_ids, context)

    rows = list(done.values())
    for split in ("dev", "test"):
        tried = {r["product_id"] for r in rows if r["split"] == split}
        got = {r["product_id"] for r in rows if r["split"] == split and r.get("result") == "usable"}
        print(f"{split}: {len(tried)} products tried, {len(got)} now have a usable page")


if __name__ == "__main__":
    main()
