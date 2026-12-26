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

from enrichment.library import model_names, name_in_head, squash

ICECAT_PRODUCTS = Path("data/raw/icecat/products")

# Units that rarely appear by accident in page code. Left out on purpose: a bare inch
# mark ("), "s", "m", "g", "a", "l", which match HTML attributes and version numbers.
UNITS = (r"(mm|cm|inch(?:es)?|kg|lbs?|w|kw|v|mah|wh|hz|khz|mhz|ghz|gb|tb|mb|ms|nits|"
         r"cd/m²|cd/m2|db|dba|°c|°f|%|rpm|ppi|dpi|px|pixels|mp|ml)")
NUM_UNIT = re.compile(r"(?<![\w.])\d+(?:[.,]\d+)?\s?" + UNITS + r"(?![a-z0-9])", re.I)
PAIR = re.compile(r"\b\d{2,5}\s?[x×]\s?\d{2,5}\b", re.I)

MIN_SPECS = 5            # below this the page counts as having no specs
NEARLY_EMPTY = 3000      # readable characters; a page with fewer specs and less text
                         # than this is "needs browser", else "too few specs" (2026-12-15)
COPY_THRESHOLD = 0.25    # at or above this the page counts as an Icecat copy
COPY_WINDOW = 80         # value must follow the feature name within this many characters

# A bot check is a block, not a page (D30, VR 2026-12-15): some sites answer an automated
# client with "Verify you are human" and HTTP 200. Only short pages count, so a real page
# that mentions "captcha" in its footer is left alone (on 513 saved pages: 28 bot checks,
# 1 long page with such a word).
BOT_SIGNS = re.compile(r"verify you are human|are you a robot|just a moment|captcha|"
                       r"checking your browser|access denied|enable javascript and cookies|"
                       r"attention required|request blocked|unusual traffic", re.I)
BOT_PAGE_MAX = 6000      # characters of head plus text

# Phase 6b (VR, 2026-12-26): walls the words above miss. Amazon answers most requests with
# "Click the button below to continue shopping" and HTTP 200; our code filed 21 of the agent's
# 24 Amazon pages as "not our product" and kept trying. Whole phrases only: a bare "continue
# shopping" also sits in the cart box of real shop pages (3 usable pages had it).
# On the 447 pages saved in Phases 5 and 6: 63 walls and 30 empty shells, all filed as
# "not our product" or "not useful" before; none of the 201 usable pages is caught.
WALL_SIGNS = re.compile(r"click the button below to continue shopping|client challenge|robot or human|"
                        r"we like real shoppers|request unsuccessful\. incapsula|pardon our interruption|"
                        r"press (&|&amp;|and) hold", re.I)
EMPTY_PAGE_MAX = 400     # characters of text: under this, with none of our fields, a page is an empty shell


# A search-results page lists many products, so it is never one product's page
# (VR, 2026-12-15; on 513 saved pages: 0 usable, 1 held, 2 already rejected).
SEARCH_RESULTS = re.compile(r"\bresults for\b|search results|\d+\s*-\s*\d+ of \d+ results", re.I)


# Reviews, blogs, forums and comparison pages are not used (VR, 2026-12-15): one review was
# of another model (Acer Vero B247Y) and they mix opinion, other markets and other models.
# Read from the page head and the address; manufacturer pages are exempt (an ASUS page and a
# Fujitsu data sheet have such words). On saved pages: 13 of 15 review-type pages caught.
REVIEW_WORDS = re.compile(r"\breview(s|ed)?\b|\bvs\.?\b|\bversus\b|\bblog\b|\bforum\b|"
                          r"\btest(bericht|berichte|s)?\b|\bhands[- ]on\b|\bdiscourse\b", re.I)


def is_review_page(head, url):
    path = re.sub(r"[-_/.]+", " ", url or "")
    return REVIEW_WORDS.search(head or "") is not None or REVIEW_WORDS.search(path) is not None


# Phase 6b (VR, 2026-12-26): results that can never pass are not opened at all. Of the agent's 87
# rejected downloads, 15 were Pinterest, Facebook or YouTube and 13 had "review" in the result's
# title. On the 1,026 pages looked at in all runs: 41 with review words in the result's title or
# address, none usable; 37 on these sites, 2 usable (a Facebook Marketplace ad and a Pinterest
# pin, neither a product page). A short list of site kinds, not of shops: it holds for any category.
SOCIAL_SITES = re.compile(r"(^|\.)(pinterest\.[a-z.]+|facebook\.com|instagram\.com|tiktok\.com|"
                          r"youtube\.com|youtu\.be|twitter\.com|x\.com|linkedin\.com)$", re.I)


def never_a_product_page(title, url, kind):
    """Known from the search result alone: a social or video site, or a review by its title or
    address (the same words is_review_page looks for after the download; the brand's own site
    is exempt there, so it is here)."""
    from urllib.parse import urlparse
    if SOCIAL_SITES.search(urlparse(url or "").hostname or ""):
        return True
    return kind != "brand site" and is_review_page(title, url)


def is_search_results(head):
    return SEARCH_RESULTS.search(head or "") is not None


def is_bot_check(head, text):
    page = (head or "") + " " + (text or "")
    return len(page) < BOT_PAGE_MAX and BOT_SIGNS.search(page) is not None


def is_wall(head, text):
    """A short page that only asks us to prove we are a person (Phase 6b)."""
    page = (head or "") + " " + (text or "")
    return len(page) < BOT_PAGE_MAX and WALL_SIGNS.search(page) is not None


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


# ---------------------------------------------------------------------------
# Sibling check (VR, 2026-12-15, after the Tavily test let "Acer Vero B247Y Gbmiprzx"
# through for our "B247Y bmiprx"). The identity check only asks whether our model code is
# in the page head; a sibling version of the same family passes it. A page with a sign of
# being a sibling is HELD (kept apart, not used, decided later), not thrown away.
#
#   A. part code: our part code ends after a dot, slash or dash (UM.QB7EE.001); the head
#      shows the same start with another ending (UM.QB7EE.G14) and not ours.
#   B. version tag: our title has a version tag right after the model code (B247Y bmiprx),
#      the head has a different one right after the same code (B247Y Gbmiprzx) and not ours.
#      A tag = letters only, 4 or more, at most one vowel (bmiprx, Gbmiprzx), so ordinary
#      words such as "monitor" or "gaming" never count. Off when our title has no tag.
# Only the page head (title, h1, PDF page 1) is read: a full page often lists other models.
# ---------------------------------------------------------------------------

TAG = re.compile(r"^[a-z]{4,}$", re.I)


def _is_tag(word):
    return bool(TAG.match(word or "")) and len(re.findall(r"[aeiou]", word.lower())) <= 1


def _part_sibling(part, head):
    part = (part or "").strip()
    cut = max(part.rfind("."), part.rfind("/"), part.rfind("-"))
    stem = part[:cut]
    if cut < 0 or len(squash(stem)) < 4 or name_in_head(part, head):
        return ""
    pattern = r"(?<![a-z0-9])" + re.escape(stem.lower()) + r"[./\-_ ]([a-z0-9]{1,6})(?![a-z0-9])"
    for match in re.finditer(pattern, (head or "").lower()):
        if squash(match.group(1)) != squash(part[cut + 1:]):
            return f"part code {stem}{part[cut]}{match.group(1).upper()}, ours {part}"
    return ""


def _tag_sibling(title, head):
    words = re.split(r"[\s,()\"/]+", title or "")
    for name in model_names(title):
        at = [i for i, w in enumerate(words) if squash(w) == squash(name.split()[-1])]
        if not at or at[0] + 1 >= len(words) or not _is_tag(words[at[0] + 1]):
            continue
        ours = words[at[0] + 1].lower()
        if ours in (head or "").lower():
            return ""
        flat = squash(name)
        pattern = r"[\s\-_]*".join(map(re.escape, flat)) + r"[\s\-_]+([a-z]{4,})(?![a-z0-9])"
        for match in re.finditer(pattern, (head or "").lower()):
            if _is_tag(match.group(1)) and match.group(1) != ours:
                return f"version tag {name} {match.group(1)}, ours {name} {ours}"
    return ""


def sibling_sign(row, head):
    """Why the page head looks like a sibling of our product ('' when it does not)."""
    return _part_sibling(row.get("model_number"), head) or _tag_sibling(row.get("name"), head)
