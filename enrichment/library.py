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

LIBRARY_DIR = Path("data/library")                 # Phase 2 manufacturer pages
STATUS_FILE = Path("data/library_status.csv")
LIBRARY_4B_DIR = Path("data/library_4b")           # Phase 4b pages found by web search
LIBRARY_4B_STATUS = Path("data/library_4b_status.csv")
MANUFACTURER_SOURCES = {"sitemap", "manufacturer", "search-manufacturer"}   # a brand's own site
UNIT_LIKE = re.compile(r"^\d+(\.\d+)?(hz|in|cm|mm|k|w|ms|nits)?$|^qd-?oled$"
                       r"|^\d{3,4}[x×]\d{3,4}$", re.I)   # a resolution is never a model code (VR, 2026-12-15)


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


# ---------------------------------------------------------------------------
# Library search (decisions 2026-12-07): the strict tier finds its page in the
# whole library, not through a hand-made product -> page link.
#
#   model_names(title)   names to look for: code-like words from the title,
#                        region tail dropped (34WP65CP-B.AEU -> 34WP65CP-B),
#                        generation marker kept (E24u G5, not E24u).
#   name_in_head(n, h)   whole-code match: case, spaces and hyphens ignored, dots
#                        too unless between two digits (2026-12-15); the
#                        name may not run on into a longer code (S2721D is not
#                        found in "S2721DS"). Letters glued in front are allowed
#                        ("FlexScanEV2736W"), a digit in front is not (VR, 2026-12-07).
#   build_index()        every usable saved page: golden products and sibling
#                        distractors alike. Only pages whose fetch status is
#                        "found" count; byte-identical files are kept once.
#   library_page_for()   one page carries the name -> match; none -> not found;
#                        two or more -> ambiguous, goes to review.
# ---------------------------------------------------------------------------

import csv
import hashlib

REGION_TAIL = re.compile(r"\.[A-Za-z]{2,4}$")
GENERATION = re.compile(r"^G\d{1,2}$", re.I)


def model_names(title):
    words = [w.strip(".-") for w in re.split(r"[\s,()\"/]+", title or "")]
    names = []
    for i, word in enumerate(words):
        if word not in model_candidates(word):
            continue
        name = REGION_TAIL.sub("", word)
        if i + 1 < len(words) and GENERATION.match(words[i + 1]):
            name = f"{name} {words[i + 1]}"
        names.append(name)
    return names


def name_in_head(name, head):
    flat = squash(name)
    if not flat:
        return False
    # Between two characters of the code the head may have spaces, hyphens or
    # underscores; dots too (UM.JX2EE.P04, 9H.LCGLB.QPL), except between two digits,
    # so a size like "23.8" never reads as the code "238" (VR, 2026-12-15).
    pattern = r"(?<![0-9])" + re.escape(flat[0])
    for before, char in zip(flat, flat[1:]):
        gap = r"[\s\-_]*" if before.isdigit() and char.isdigit() else r"[\s\-_.]*"
        pattern += gap + re.escape(char)
    pattern += r"(?![a-z0-9])"
    return re.search(pattern, (head or "").lower()) is not None


def build_index(library_dir=LIBRARY_DIR, status_file=STATUS_FILE):
    """[(page_id, head, text)] for every usable page in the library."""
    usable = None
    if status_file and Path(status_file).exists():
        usable = {r["product_id"] for r in csv.DictReader(Path(status_file).open())
                  if r["status"] == "found"}
    index, seen = [], set()
    for path in sorted(Path(library_dir).glob("*.*")):
        page_id = path.stem
        if usable is not None and page_id not in usable:
            continue
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest in seen:
            continue
        seen.add(digest)
        head, text = pdf_parts(data) if data[:5] == b"%PDF-" else html_parts(data.decode("utf-8", "replace"))
        index.append((page_id, head, text))
    return index


LIST_SEP = r"\s*(?:,?\s+and\b|/|,|&)\s*"
LIST_CODE = r"[A-Za-z]*\d[A-Za-z0-9\-]*"
CODE_LIST = re.compile(rf"{LIST_CODE}(?:{LIST_SEP}{LIST_CODE})+")
PIXELS = re.compile(r"^\d{3,5}x\d{3,5}$", re.I)


def models_listed(head):
    """Model codes the page head lists side by side, e.g. "LE1902x, LE2002x, and LE2202x".

    A list counts when it holds two or more different codes and at least two of them start
    with the same two letters (one family). Resolution lists ("640x480, 720x400") don't count.
    Returns [] when the head lists one model only (decisions 2026-12-07, VR).
    """
    for match in CODE_LIST.finditer(head or ""):
        codes = {squash(c) for c in re.split(LIST_SEP, match.group())
                 if model_candidates(c) and not PIXELS.match(c)}
        if len(codes) > 1 and len({c[:2] for c in codes}) < len(codes):
            return sorted(codes)
    return []


SHORT_CODE = 4   # a matched code this short needs our part code on the page too (VR, 2026-12-15)


def our_codes(row):
    """Our model names and part code, squashed."""
    part = squash((row.get("model_number") or "").split("#")[0])
    return {squash(n) for n in model_names(row.get("name"))} | ({part} if part else set())


def strong_match(row, matched, page):
    """A page matched only on a short code (T35F, 242C) is ours only if our part code is on it too.

    Short family codes are shared by every size and series in the family (VR, 2026-12-15).
    """
    if any(len(squash(c)) > SHORT_CODE for c in matched):
        return True
    part = squash((row.get("model_number") or "").split("#")[0])
    return len(part) > SHORT_CODE and part in squash(page)


def other_models(row, matched, head):
    """Other codes of our family named in the page head: LCD72VM on our LCD52VM's page.

    A family code here starts with the same 3 characters as the code we matched and is at
    most 1 character longer or shorter. Our own codes, and longer or shorter forms of them
    (27GR83Q-B.AEU for 27GR83Q-B), don't count (Claude's design, handed over by VR 2026-12-15).
    """
    ours = our_codes(row)
    found = set()
    for m in map(squash, matched):
        for word in model_candidates(head):
            c = squash(word)
            if PIXELS.match(word) or any(c in o or o in c for o in ours):
                continue
            if c[:3] == m[:3] and abs(len(c) - len(m)) <= 1:
                found.add(c)
    return sorted(found)


def library_page_for(row, index):
    """(page_text, reason, page_id). page_text is None unless exactly one page matches.

    A page whose head lists several models is not used: nothing is filled from it and
    the product goes to review (reason starts with "several models").
    """
    names = model_names(row.get("name"))
    if not names:
        return None, "no model name in title", None
    hits = {}
    for page_id, head, text in index:
        matched = [n for n in names if name_in_head(n, head)]
        if matched:
            hits[page_id] = (matched[0], text)
    if not hits:
        return None, f"model name {'/'.join(names)} not in any page head", None
    if len(hits) > 1:
        return None, f"ambiguous: {len(hits)} pages carry the name ({', '.join(sorted(hits))})", None
    (page_id, (name, text)), = hits.items()
    head = next(h for p, h, _ in index if p == page_id)
    listed = models_listed(head) or other_models(row, [name], head)
    if listed:
        return None, f"several models on page {page_id} ({'/'.join(listed)})", None
    if not strong_match(row, [name], head + " " + text):
        return None, f"short code {name} on page {page_id}, part code not on page", None
    return text, f"library match on {name}: {page_id}", page_id
