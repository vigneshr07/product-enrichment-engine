"""Reference library pilot: fetch 10 manufacturer pages once and check what we got.

For each URL in data/library_pilot_urls.csv:
  1. Download it with plain code (no browser), honest client name, 30 s timeout.
  2. Save the raw bytes to data/library/<product_id>.<html|pdf> (local only).
  3. Report: did the fetch work, how big, HTML or PDF, and (HTML only for now)
     does the page text contain the product's model number and some specs.

Questions the pilot answers: do sites block plain code? Are specs in the page
text, or only drawn later by JavaScript? How many are PDFs?

Run:  uv run python -m enrichment.library_pilot
"""

import csv
import html
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

URLS = Path("data/library_pilot_urls.csv")
INPUT = Path("data/golden/dev_input.csv")
OUT = Path("data/library")
CLIENT = "enrichment-rebuild-pilot/0.1 (learning project)"
SPEC_HINTS = ["hz", "hdmi", "1920", "2560", "3840", "1366", "3440", "mm", "cd/m"]


def squash(text):
    """Lower case, letters and digits only: 'S27R652FDU' and 's27r-652 fdu' compare equal."""
    return re.sub(r"[^a-z0-9]", "", text.lower())


def page_text(raw_html):
    """Rough visible text of an HTML page: drop scripts and styles, then all tags."""
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", raw_html)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(text))


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": CLIENT})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.headers.get("Content-Type", ""), response.read()
    except urllib.error.HTTPError as error:
        return error.code, "", b""
    except (urllib.error.URLError, OSError) as error:
        return f"failed: {error}", "", b""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    products = {r["product_id"]: r for r in csv.DictReader(INPUT.open())}
    for row in csv.DictReader(URLS.open()):
        product = products[row["product_id"]]
        status, ctype, body = fetch(row["url"])
        is_pdf = body[:5] == b"%PDF-" or "pdf" in ctype
        kind = "pdf" if is_pdf else "html"
        if body:
            (OUT / f"{row['product_id']}.{kind}").write_bytes(body)

        line = f"{row['brand']:8} status={status} {kind} {len(body) // 1024} KB"
        if body and not is_pdf:
            text = page_text(body.decode("utf-8", "replace"))
            flat = squash(text)
            part = squash(product["model_number"])
            hints = [h for h in SPEC_HINTS if h in text.lower()]
            line += (f" | text {len(text) // 1024} KB | part code {product['model_number']}"
                     f" on page: {part in flat} | spec hints: {len(hints)}/{len(SPEC_HINTS)}")
        print(line)
        time.sleep(2)   # be polite: one request every 2 seconds


if __name__ == "__main__":
    main()
