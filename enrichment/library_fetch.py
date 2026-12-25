"""Reference library: download each manufacturer page once and record what we got.

Input:  data/library_urls.csv (committed): one row per golden product, plus sibling
        pages as distractors (role = distractor).
Output: data/library/<id>.<html|pdf> (local only, gitignored), and
        data/library_status.csv (committed): one row per URL row, with a status.

Rules (decisions 2026-12-06):
  - Plain download, honest client name, no browser, 30 s timeout, 2 s between requests.
  - Fetched once: if data/library/<id>.* exists, the saved copy is used, never re-downloaded.
    A row that already has a status (blocked, not-found) is not asked again either,
    unless it is named with --retry (for a row whose URL was corrected by hand).
  - Never get around a block. A 401/403/429 or a timeout is recorded as "blocked".
  - Certificates are checked against the Mac's own list (/etc/ssl/cert.pem) when it
    exists. That fixes our side's certificate setup (the pilot's HP error); it does not
    switch any check off.

Status per row:
  found      downloaded, and the text has at least MIN_HINTS spec hints
  blocked    401/403/429, timeout or connection refused
  not-found  no URL found by search, 404/410, or no specs in the downloaded text
             (likely a JavaScript page that draws its specs after loading)

Run:    uv run python -m enrichment.library_fetch --split dev
Retry:  uv run python -m enrichment.library_fetch --split dev --retry ic-123 ic-456
"""

import argparse
import csv
import http.client
import ssl
import time
import urllib.error
import urllib.request
from pathlib import Path

from enrichment.library import LIBRARY_DIR, STATUS_FILE, html_parts, pdf_parts

URLS = Path("data/library_urls.csv")
STATUS = STATUS_FILE
OUT = LIBRARY_DIR
CLIENT = "enrichment-rebuild/0.2 (learning project; one request every 2 s)"
SPEC_HINTS = ["hz", "hdmi", "1920", "2560", "3840", "1366", "1440", "mm", "cd/m"]
MIN_HINTS = 3
FIELDS = ["product_id", "split", "brand", "role", "http", "final_url", "type", "kb",
          "text_chars", "spec_hints", "status", "reason"]
SYSTEM_CERTS = Path("/etc/ssl/cert.pem")
BLOCKED_CODES = {401, 403, 429}
GONE_CODES = {404, 410}


def ssl_context():
    if SYSTEM_CERTS.exists():
        return ssl.create_default_context(cafile=str(SYSTEM_CERTS))
    return ssl.create_default_context()


def fetch(url, context):
    """(http, final_url, body). http is the status code, or a short error text."""
    request = urllib.request.Request(url, headers={"User-Agent": CLIENT})
    try:
        with urllib.request.urlopen(request, timeout=30, context=context) as response:
            return response.status, response.url, response.read()
    except urllib.error.HTTPError as error:
        return error.code, url, b""
    except http.client.HTTPException as error:   # the site stopped sending half way (fresh 45, 2026-12-25)
        return f"failed: connection dropped ({type(error).__name__})", url, b""
    except (urllib.error.URLError, OSError) as error:
        reason = getattr(error, "reason", error)
        return f"failed: {str(reason)[:60]}", url, b""


def classify(http, body, hints):
    """(status, reason) for one row."""
    if not body:
        if http in BLOCKED_CODES:
            return "blocked", f"http {http}"
        if http in GONE_CODES:
            return "not-found", f"http {http} (url gone)"
        if isinstance(http, str) and ("timed out" in http or "refused" in http or "reset" in http):
            return "blocked", http
        return "not-found", f"no content ({http})"
    if hints < MIN_HINTS:
        return "not-found", f"only {hints} spec hints in text (likely JavaScript page)"
    return "found", f"{hints} spec hints"


def read_text(body):
    """(type, text) of a saved page; text is empty if the PDF can't be read."""
    if body[:5] == b"%PDF-":
        try:
            return "pdf", pdf_parts(body)[1]
        except Exception as error:   # a broken PDF should not stop the run
            return "pdf", ""
    return "html", html_parts(body.decode("utf-8", "replace"))[1]


def load_status():
    if not STATUS.exists():
        return {}
    return {r["product_id"]: r for r in csv.DictReader(STATUS.open())}


def save_status(rows):
    with STATUS.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for key in sorted(rows):
            writer.writerow(rows[key])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test"], required=True)
    parser.add_argument("--retry", nargs="*", default=[], help="ids whose URL was corrected")
    args = parser.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    context = ssl_context()
    status = load_status()
    rows = [r for r in csv.DictReader(URLS.open()) if r["split"] == args.split]
    for n, row in enumerate(rows, 1):
        pid, url = row["product_id"], row["url"].strip()
        out = {k: row[k] for k in ("product_id", "split", "brand", "role")}
        saved = sorted(OUT.glob(f"{pid}.*"))
        if not saved and pid in status and pid not in args.retry:
            continue   # fetched once already; the earlier result stands
        if not url and not saved:
            out.update(http="", final_url="", type="", kb=0, text_chars=0, spec_hints=0,
                       status="not-found", reason=row["note"] or "no url")
            status[pid] = out
            continue
        if saved:
            http, final_url, body = "saved copy", status.get(pid, {}).get("final_url", url), saved[0].read_bytes()
        else:
            http, final_url, body = fetch(url, context)
            time.sleep(2)   # be polite: one request every 2 seconds
            if body:
                kind = "pdf" if body[:5] == b"%PDF-" else "html"
                (OUT / f"{pid}.{kind}").write_bytes(body)
        kind, text = read_text(body) if body else ("", "")
        hints = sum(h in text.lower() for h in SPEC_HINTS)
        result, reason = classify(http, body, hints)
        out.update(http=http, final_url=final_url, type=kind, kb=len(body) // 1024,
                   text_chars=len(text), spec_hints=hints, status=result, reason=reason)
        status[pid] = out
        save_status(status)   # after every row, so a stopped run loses nothing
        print(f"{n:3}/{len(rows)} {row['brand'][:10]:10} {pid:28} {str(http)[:30]:30} {result}", flush=True)
    save_status(status)

    mine = [status[r["product_id"]] for r in rows]
    for role in ("product", "distractor"):
        group = [s for s in mine if s["role"] == role]
        counts = {k: sum(s["status"] == k for s in group) for k in ("found", "blocked", "not-found")}
        print(f"{role}: {len(group)} rows, {counts}")


if __name__ == "__main__":
    main()
