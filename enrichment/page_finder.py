"""Phase 4b page finder, step 1: candidate pages from manufacturer sitemaps (D64 to D66).

For every golden product without a usable page, read its brand's sitemaps and list the
page addresses that carry its model name or part code. Writes data/page_candidates.csv
(committed: addresses only, no page content). Downloading and checking the candidates
(identity, specs, Icecat copy) is the next step.

Run:  uv run python -m enrichment.page_finder --brands Acer ASUS
      (no --brands: every brand that has a product without a usable page)
"""

import argparse
import csv
from pathlib import Path

from enrichment.library import build_index, library_page_for
from enrichment.library_fetch import fetch, ssl_context
from enrichment.sitemaps import candidates, set_category_words, site_pages

SITES = Path("data/brand_sites.csv")
STATUS = Path("data/library_status.csv")
OUT = Path("data/page_candidates.csv")
FIELDS = ["product_id", "split", "brand", "source", "url", "matched_code"]


def products_without_page():
    """Golden products with no usable page: none saved, or none that passes the identity
    check (wrong page saved, several models, family manual)."""
    index = build_index()
    rows = []
    for split in ("dev", "test"):
        for r in csv.DictReader(Path(f"data/golden/{split}_input.csv").open()):
            text, reason, _ = library_page_for(r, index)
            if text is None:
                rows.append({**r, "split": split, "why_no_page": reason})
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--brands", nargs="*")
    parser.add_argument("--max-files", type=int, default=15)
    parser.add_argument("--category-words", nargs="*", default=["monitor", "display"])
    args = parser.parse_args()
    set_category_words(args.category_words)

    sites = {r["brand"]: r["domains"].split() for r in csv.DictReader(SITES.open())}
    todo = products_without_page()
    brands = args.brands or sorted({r["brand"] for r in todo})
    context = ssl_context()
    out, summary = [], []
    for brand in brands:
        rows = [r for r in todo if r["brand"] == brand]
        found_for = set()
        for domain in sites.get(brand, []):
            pages, allowed, notes = site_pages(domain, fetch, context, args.max_files)
            for row in rows:
                for url, code in candidates(row, pages, allowed):
                    out.append({"product_id": row["product_id"], "split": row["split"], "brand": brand,
                                "source": "sitemap", "url": url, "matched_code": code})
                    found_for.add(row["product_id"])
            summary.append(f"{brand:18} {domain:28} {len(pages):7} pages  {'; '.join(notes)}")
        summary.append(f"{brand:18} {len(found_for)} of {len(rows)} products have a candidate")
    if OUT.exists():   # keep earlier results for brands not run this time
        out = [r for r in csv.DictReader(OUT.open()) if r["brand"] not in brands] + out
    with OUT.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(out)
    print("\n".join(summary))
    print(f"{len(out)} candidate addresses written to {OUT}")


if __name__ == "__main__":
    main()
