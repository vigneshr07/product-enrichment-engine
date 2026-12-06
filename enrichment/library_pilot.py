"""Reference library pilot: fetch 10 manufacturer pages once and check what we got.

For each URL in data/library_pilot_urls.csv:
  1. Download it with plain code (no browser), honest client name, 30 s timeout.
     Fetched once: if the file is already in data/library/, the saved copy is used.
  2. Save the raw bytes to data/library/<product_id>.<html|pdf> (local only).
  3. Get the text: HTML tags stripped, or PDF text via pypdf.
  4. Identity check (decisions 2026-12-06): pick model-name candidates from the
     product title, and look for them in the page's head (HTML <title> and <h1>,
     PDF first page) and anywhere in the text. Part code checked too.
  5. Count a few spec hints, to see whether specs are in the text at all.

Run:  uv run python -m enrichment.library_pilot
"""

import csv
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from enrichment.library import html_parts, model_candidates, pdf_parts, squash

URLS = Path("data/library_pilot_urls.csv")
INPUT = Path("data/golden/dev_input.csv")
OUT = Path("data/library")
CLIENT = "enrichment-rebuild-pilot/0.1 (learning project)"
SPEC_HINTS = ["hz", "hdmi", "1920", "2560", "3840", "1366", "3440", "mm", "cd/m"]

def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": CLIENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, b""
    except (urllib.error.URLError, OSError) as error:
        return f"failed ({str(error)[:40]})", b""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    products = {r["product_id"]: r for r in csv.DictReader(INPUT.open())}
    for row in csv.DictReader(URLS.open()):
        pid = row["product_id"]
        product = products[pid]
        saved = sorted(OUT.glob(f"{pid}.*"))
        if saved:
            status, body = "saved copy", saved[0].read_bytes()
        else:
            status, body = fetch(row["url"])
            time.sleep(2)   # be polite: one request every 2 seconds
        is_pdf = body[:5] == b"%PDF-"
        if body and not saved:
            (OUT / f"{pid}.{'pdf' if is_pdf else 'html'}").write_bytes(body)

        print(f"\n{row['brand']}: {product['name'][:60]}")
        print(f"  fetch: {status}, {'pdf' if is_pdf else 'html'}, {len(body) // 1024} KB")
        if not body:
            continue
        head, text = pdf_parts(body) if is_pdf else html_parts(body.decode("utf-8", "replace"))
        flat_head, flat_text = squash(head), squash(text)
        hints = [h for h in SPEC_HINTS if h in text.lower()]
        print(f"  text: {len(text) // 1024} KB, spec hints {len(hints)}/{len(SPEC_HINTS)}")
        for name in model_candidates(product["name"]):
            n = squash(name)
            print(f"  model name '{name}': in head {n in flat_head}, anywhere {n in flat_text}")
        part = squash(product["model_number"])
        print(f"  part code '{product['model_number']}': anywhere {part in flat_text}")


if __name__ == "__main__":
    main()
