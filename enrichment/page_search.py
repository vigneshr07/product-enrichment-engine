"""Phase 4b page finder, search step: candidate pages from Tavily (D64, D66).

Per product, two searches (1 credit each on Tavily's basic search):
  1. manufacturer: limited to the brand's own domains (data/brand_sites.csv), any country site
  2. open: the whole web, Icecat and its mirrors left out
A result becomes a candidate only if one of the product's codes is in its address or title
(the identity check on the downloaded page needs the code in the page head anyway, so a
result without it would only cost a download). acer.com is skipped: Acer blocks
non-browser clients on purpose (D30, #31).

Writes candidates to data/page_candidates.csv (source search-manufacturer or search-other),
and every raw result to data/runs/tavily_results.jsonl (local) for review.
Then run enrichment.page_verify to download and check them.

Run:  uv run python -m enrichment.page_search --products ic-1 ic-2 ...
The key is read from TAVILY_API_KEY (environment or .env); it is never printed or saved.
"""

import argparse
import csv
import json
import os
import time
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

from enrichment.library_fetch import ssl_context
from enrichment.sitemaps import code_in_url, codes_for, squash

API = "https://api.tavily.com/search"
SITES = Path("data/brand_sites.csv")
CANDIDATES = Path("data/page_candidates.csv")
RAW = Path("data/runs/tavily_results.jsonl")
FIELDS = ["product_id", "split", "brand", "source", "url", "matched_code"]
EXCLUDE = ["icecat.biz", "icecat.com", "icecat.co.uk"]
OFF_LIMITS = ["acer.com"]   # blocks non-browser clients on purpose


def api_key():
    if os.environ.get("TAVILY_API_KEY"):
        return os.environ["TAVILY_API_KEY"]
    for line in Path(".env").read_text().splitlines():
        if line.startswith("TAVILY_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit("TAVILY_API_KEY not set")


def search(query, key, context, include=None, max_results=10):
    body = {"query": query, "search_depth": "basic", "max_results": max_results,
            "exclude_domains": EXCLUDE}
    if include:
        body["include_domains"] = include
    request = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json",
                                              "Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(request, timeout=60, context=context) as response:
        return json.loads(response.read())["results"]


def root(domain):
    """www.acer.com -> acer.com; rog.asus.com -> asus.com."""
    return ".".join(domain.split(".")[-2:])


def on_domain(url, roots):
    host = urlparse(url).hostname or ""
    return any(host == r or host.endswith("." + r) for r in roots)


def matched_code(row, result):
    title = squash(result.get("title", ""))
    for code in codes_for(row):
        if code_in_url(code, result["url"]) or (squash(code) and squash(code) in title):
            return code
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--products", nargs="+", required=True)
    parser.add_argument("--max-searches", type=int, default=300)
    parser.add_argument("--max-minutes", type=float, default=15)
    args = parser.parse_args()

    rows = {}
    for split in ("dev", "test"):
        for r in csv.DictReader(Path(f"data/golden/{split}_input.csv").open()):
            rows[r["product_id"]] = {**r, "split": split}
    sites = {r["brand"]: r["domains"].split() for r in csv.DictReader(SITES.open())}
    key, context = api_key(), ssl_context()
    RAW.parent.mkdir(parents=True, exist_ok=True)
    start, searches, out = time.time(), 0, []

    for pid in args.products:
        row = rows[pid]
        roots = sorted({root(d) for d in sites.get(row["brand"], [])})
        name, part = row["name"].strip(), (row.get("model_number") or "").strip()
        if row["brand"].lower() not in name.lower():
            name = f'{row["brand"]} {name}'
        if part and squash(part) not in squash(name):
            name = f"{name} {part}"
        query = f"{name} specifications"   # the product title, plus the part code
        seen = set()
        for kind, include in (("manufacturer", roots), ("open", None)):
            if searches >= args.max_searches or time.time() - start > args.max_minutes * 60:
                print(f"cap reached after {searches} searches, {time.time() - start:.0f} s")
                break
            if kind == "manufacturer" and not roots:
                continue
            try:
                results = search(query, key, context, include)
            except Exception as error:   # report and go on; nothing is retried
                print(f"{pid} {kind} search failed: {error}")
                results = []
            searches += 1
            with RAW.open("a") as f:
                f.write(json.dumps({"product_id": pid, "kind": kind, "query": query,
                                    "results": [{k: r.get(k) for k in ("url", "title", "score")}
                                                for r in results]}) + "\n")
            kept = 0
            for r in results:
                url = r["url"]
                if url in seen or on_domain(url, OFF_LIMITS):
                    continue
                code = matched_code(row, r)
                if not code:
                    continue
                seen.add(url)
                kept += 1
                source = "search-manufacturer" if on_domain(url, roots) else "search-other"
                out.append({"product_id": pid, "split": row["split"], "brand": row["brand"],
                            "source": source, "url": url, "matched_code": code})
            print(f"{pid:14} {row['brand'][:10]:10} {kind:12} {len(results):2} results, {kept} kept")

    if CANDIDATES.exists():   # keep candidates of other products
        keep = [r for r in csv.DictReader(CANDIDATES.open()) if r["product_id"] not in args.products]
        out = keep + out
    with CANDIDATES.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(out)
    print(f"{searches} searches in {time.time() - start:.0f} s; {CANDIDATES} now has {len(out)} rows")


if __name__ == "__main__":
    main()
