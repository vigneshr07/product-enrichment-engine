"""Checks on a candidate page, for the Phase 4b page finder. Nothing here is monitor-specific.

spec_count(text)
    How many different "number + unit" values the page shows (27 inch, 144 Hz, 4.5 kg,
    1920 x 1080). A page whose specs are drawn by JavaScript shows almost none in its
    downloaded text. Replaces the monitor word list ("hz", "hdmi") of library_fetch.
    Measured 2026-12-14 on the saved library: usable pages 6 to 126 (median 30),
    JavaScript shells 0 to 7 (median 0), one real spec page among the shells at 13.

icecat_copy_score(text, icecat_json)
    Share of the product's Icecat spec rows (feature name + Icecat's own way of writing the
    value, e.g. "Display diagonal" ... "54.6 cm (21.5")") that the page reproduces. Icecat is
    our answer key, so a page that copies it would raise the score without the pipeline
    getting better (assumption #9, D64). Applied to every page, manufacturer sites included:
    the Ernitec page on ernitec.com scored 0.82 (its site shows Icecat's table).
    Measured 2026-12-14: other saved manufacturer pages at most 0.13; synthetic retailer
    copies showing 30% of the table score 0.26 or more.
"""

import json
import re
from pathlib import Path

ICECAT_PRODUCTS = Path("data/raw/icecat/products")

# Units that rarely appear by accident in page code. Left out on purpose: a bare inch
# mark ("), "s", "m", "g", "a", "l", which match HTML attributes and version numbers.
UNITS = (r"(mm|cm|inch(?:es)?|kg|lbs?|w|kw|v|mah|wh|hz|khz|mhz|ghz|gb|tb|mb|ms|nits|"
         r"cd/m²|cd/m2|db|dba|°c|°f|%|rpm|ppi|dpi|px|pixels|mp|ml)")
NUM_UNIT = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?\s?" + UNITS + r"(?![a-z0-9])", re.I)
PAIR = re.compile(r"\b\d{2,5}\s?[x×]\s?\d{2,5}\b", re.I)

MIN_SPECS = 5            # below this the page counts as having no specs
COPY_THRESHOLD = 0.25    # at or above this the page counts as an Icecat copy
COPY_WINDOW = 80         # value must follow the feature name within this many characters


def spec_count(text):
    found = {m.group(0).lower().replace(" ", "") for m in NUM_UNIT.finditer(text or "")}
    found |= {m.group(0).lower().replace(" ", "") for m in PAIR.finditer(text or "")}
    return len(found)


def _norm(text):
    return re.sub(r"\s+", " ", (text or "").lower())


def icecat_rows(icecat_json):
    """[(feature name, presentation value)] from an Icecat product record (dict)."""
    data = icecat_json.get("data", icecat_json)
    rows = []
    for group in data.get("FeaturesGroups", []):
        for feature in group.get("Features", []):
            name = feature["Feature"]["Name"]["Value"]
            value = feature.get("PresentationValue", "")
            if len(value) >= 2 and value not in ("Yes", "No"):
                rows.append((_norm(name), _norm(value)))
    return rows


def icecat_copy_score(text, icecat_json):
    rows = icecat_rows(icecat_json)
    if not rows:
        return 0.0
    page = _norm(text)
    hits = 0
    for name, value in rows:
        for match in re.finditer(re.escape(name), page):
            if value in page[match.end(): match.end() + COPY_WINDOW]:
                hits += 1
                break
    return hits / len(rows)


def load_icecat(icecat_id, products_dir=ICECAT_PRODUCTS):
    return json.loads((Path(products_dir) / f"{icecat_id}.json").read_text())
