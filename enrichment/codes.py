"""A product's codes, and whether a web address carries one of them (Phase 4b).

Used by the page search (keep a search result only if its address, title or snippet names
one of our codes) and by the page checks. Moved here from the old sitemap reader, which
was dropped in favour of web search (cleanup 2026-12-15). No network.
"""

import re

from enrichment.library import model_names, name_in_head, squash


def url_words(url):
    """The path of an address as words: '/gb-en/pdp/UM.QV7EE.A11' -> 'gb en pdp um qv7ee a11'."""
    path = url.split("://", 1)[-1].split("/", 1)[-1]
    return re.sub(r"[^a-z0-9]+", " ", path.lower())


def codes_for(row):
    """Codes to look for: model names from the title, plus the part code."""
    codes = model_names(row.get("name"))
    part = (row.get("model_number") or "").strip()
    if part and len(squash(part)) >= 5 and squash(part) not in {squash(c) for c in codes}:
        codes.append(part)
    return codes


def code_in_url(code, url):
    flat = squash(code)
    if not flat:
        return False
    if name_in_head(code, url_words(url)):
        return True
    # part codes with dots or hyphens kept whole in the address: UM.QV7EE.A11
    return re.search(r"(?<![a-z0-9])" + re.escape(flat) + r"(?![a-z0-9])",
                     re.sub(r"[.\-_]", "", url.lower())) is not None
