"""Reference library: saved manufacturer pages, and the strict-tier identity check.

Pages live in data/library/<product_id>.<html|pdf> (local only, fetched once).

page_for(row) -> (page_text, reason)
    page_text is the page's text if the page passes the identity check, else None.
    reason says what happened, for the output row and the report.

Identity check (decisions 2026-12-06): the model name, taken from the product
title, must appear in the page's head: the HTML <title> or <h1>, or a PDF's
first page. Case, spaces and hyphens are ignored; every other character counts,
so a different suffix (-W6 vs -B6) is not a match.
"""

import html
import io
import re
from pathlib import Path

from pypdf import PdfReader

LIBRARY_DIR = Path("data/library")
UNIT_LIKE = re.compile(r"^\d+(\.\d+)?(hz|in|cm|mm|k|w|ms|nits)?$|^qd-?oled$", re.I)


def squash(text):
    """Lower case, letters and digits only: 'S27R652FDU' and 's27r-652 fdu' compare equal."""
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def model_candidates(title):
    """Code-like words in the title: letters and digits mixed, at least 4 long, not a unit."""
    found = []
    for word in re.split(r"[\s,()\"/]+", title or ""):
        word = word.strip(".-")
        flat = squash(word)
        if (len(flat) >= 4 and re.search(r"[a-z]", flat) and re.search(r"\d", flat)
                and not UNIT_LIKE.match(word)):
            found.append(word)
    return found


def _strip_tags(fragment):
    fragment = re.sub(r"(?s)<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(fragment)).strip()


def html_parts(raw):
    """(head, text): head = <title> and <h1> text; text = visible text without scripts."""
    heads = re.findall(r"(?is)<title[^>]*>(.*?)</title>|<h1[^>]*>(.*?)</h1>", raw)
    head = _strip_tags(" ".join(a + " " + b for a, b in heads))
    body = re.sub(r"(?is)<(script|style|nav|header|footer)\b.*?</\1>", " ", raw)
    return head, _strip_tags(body)


def pdf_parts(data):
    """(head, text): head = first page text; text = all pages."""
    pages = [page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages]
    clean = [re.sub(r"[ \t]+", " ", p) for p in pages]
    return (clean[0] if clean else ""), "\n".join(clean)


def read_page(product_id, library_dir=LIBRARY_DIR):
    """(head, text) of the saved page, or None if there is no saved page."""
    saved = sorted(library_dir.glob(f"{product_id}.*"))
    if not saved:
        return None
    data = saved[0].read_bytes()
    if data[:5] == b"%PDF-":
        return pdf_parts(data)
    return html_parts(data.decode("utf-8", "replace"))


def page_for(row, library_dir=LIBRARY_DIR):
    parts = read_page(row["product_id"], library_dir)
    if parts is None:
        return None, "no page in library"
    head, text = parts
    names = model_candidates(row.get("name"))
    if not names:
        return None, "no model name in title"
    matched = [n for n in names if squash(n) in squash(head)]
    if not matched:
        return None, f"model name {'/'.join(names)} not in page head"
    return text, f"exact match on {matched[0]}"
