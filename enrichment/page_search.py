"""Phase 4b page finder, search step: candidate pages from Tavily (D64, D66).

Per product, two searches (1 credit each on Tavily's basic search):
  1. manufacturer: limited to the brand's own domains (data/brand_sites.csv), any country site
  2. open: the whole web, Icecat and its mirrors left out
A result becomes a candidate if one of the product's codes is in its address, its title or
Tavily's text snippet (the identity check on the downloaded page decides; a result with
none of these would only cost a download), or if it is a PDF with no real title (search
services often give a PDF its address as its title, so the code can't be seen until the
file is read; the HP EliteOne 1000 data sheets were dropped this way, 2026-12-15). acer.com is skipped: Acer blocks
non-browser clients on purpose (D30, #31). Every Icecat site is skipped: Icecat is the answer key.

Writes candidates to data/page_candidates.csv (source search-manufacturer or search-other),
and every raw result to data/runs/tavily_results.jsonl (local) for review.
Then run enrichment.page_verify to download and check them.

Second, looser search (VR, 2026-12-15), --loose: the query is the brand plus the model
code(s) from the title only, no part code, no other title words, no "specifications"; a
product whose title has no model code uses its part code. New results are added to the
product's candidates; its earlier candidates are kept (pages already tried are not
downloaded again).

Run:  uv run python -m enrichment.page_search --products ic-1 ic-2 ... [--loose]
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

from enrichment.library import model_names
from enrichment.library_fetch import ssl_context
from enrichment.sitemaps import code_in_url, codes_for, squash

API = "https://api.tavily.com/search"
SITES = Path("data/brand_sites.csv")
CANDIDATES = Path("data/page_candidates.csv")
RAW = Path("data/runs/tavily_results.jsonl")
FIELDS = ["product_id", "split", "brand", "source", "url", "matched_code"]
# Icecat is our answer key, so none of its sites may feed a page (VR, 2026-12-15: country
# sites icecat.us, .es, .dk, .lu had come through). Tavily takes only exact domains, so the
# known ones are excluded there and off_limits() catches any other icecat.<country>.
EXCLUDE = ["icecat.biz", "icecat.com", "icecat.co.uk", "icecat.us", "icecat.es", "icecat.dk",
           "icecat.lu"]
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


def off_limits(url):
    """acer.com, or any Icecat site (icecat.<anything>, any subdomain)."""
    host = urlparse(url).hostname or ""
    return on_domain(url, OFF_LIMITS) or "icecat" in host.split(".")


def untitled_pdf(result):
    """A PDF whose title is empty or just its address."""
    url, title = result["url"], (result.get("title") or "").strip()
    is_pdf = urlparse(url).path.lower().endswith(".pdf") or title.upper().startswith("[PDF]")
    return is_pdf and (not title or title.lower().startswith("http"))


def matched_code(row, result):
    """The code that made the result a candidate, 'untitled pdf', or None."""
    title = squash(result.get("title") or "")
    snippet = squash(result.get("content") or "")
    for code in codes_for(row):
        flat = squash(code)
        if code_in_url(code, result["url"]) or (flat and (flat in title or flat in snippet)):
            return code
    return "untitled pdf" if untitled_pdf(result) else None


def loose_query(row):
    """Brand plus the title's model code(s); the part code when the title has none."""
    codes = model_names(row["name"]) or [(row.get("model_number") or "").strip()]
    return " ".join([row["brand"]] + [c for c in codes if c])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--products", nargs="+", required=True)
    parser.add_argument("--max-searches", type=int, default=300)
    parser.add_argument("--max-minutes", type=float, default=15)
    parser.add_argument("--loose", action="store_true", help="second search: brand + model code only")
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
        if args.loose:
            query = loose_query(row)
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
                                    "results": [{"url": r.get("url"), "title": r.get("title"),
                                                 "score": r.get("score"),
                                                 "content": (r.get("content") or "")[:400]}
                                                for r in results]}) + "\n")
            kept = 0
            for r in results:
                url = r["url"]
                if url in seen or off_limits(url):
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

    if CANDIDATES.exists():   # keep candidates of other products (and, with --loose, of these too)
        existing = list(csv.DictReader(CANDIDATES.open()))
        if args.loose:
            known = {(r["product_id"], r["url"]) for r in existing}
            out = existing + [r for r in out if (r["product_id"], r["url"]) not in known]
        else:
            out = [r for r in existing if r["product_id"] not in args.products] + out
    with CANDIDATES.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(out)
    print(f"{searches} searches in {time.time() - start:.0f} s; {CANDIDATES} now has {len(out)} rows")


if __name__ == "__main__":
    main()
