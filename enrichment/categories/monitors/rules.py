"""Monitor rules: the checks that can't be written as settings.

The engine calls these hooks (every category's rules.py has the same ones):

  NOTES                            review reasons that are only noted, never flagged
  quote_check(field, value, quote) before the value is read from the quote:
                                   (status, reason) to stop, or None
  value_check(field, value, quote, normalized, source_text)
                                   after the value is read: (status, reason) to stop, or None
  count_supported(field, kind, count, quote)
                                   for count fields: does the quote name this kind and state this count?
  cross_checks(out)                after all fields: [(field, reason)] values to reject
  weak_quote(field, quote)         confidence: the quote gives a name, not a number (level low)

Decisions behind each rule: docs/decisions.md and docs/requirements.md.
"""

import re

from enrichment import fixes
from enrichment.category import CATEGORY
from enrichment.checks import with_quote_unit
from enrichment.evidence import _squash
from enrichment.normalize import english_colors, normalize

NOTES = ("panel_type: not one of",)   # VR, 2026-12-07: left empty, noted, not flagged


# ---------- color ----------

# A color value must name a color. "Glossy finish" or "Metal" are not colors,
# even though the normalizer would map them to "other".
COLOR_WORDS = (r"\b(black|white|silver|grey|gray|red|blue|green|gold|pink|purple|beige|"
               r"brown|yellow|orange|bronze|cream|ivory|titanium|graphite|charcoal|"
               r"champagne|rose)\b")


def names_a_color(value):
    return bool(re.search(COLOR_WORDS, value or "", re.I))


def two_colors(text):
    """True if the text joins two different colors: "Black/Blue", "black and red", "Black & Silver".

    A shade written as one name ("dark blue gray", "Raven black") is one color, so only
    colors joined by a separator count (Claude's rule, handed over by VR 2026-12-15).
    """
    joined = COLOR_WORDS + r"\s*(?:/|,|&|\+|\band\b|\bwith\b)\s*(?:\w+\s+)?" + COLOR_WORDS
    for m in re.finditer(joined, text or "", re.I):
        a, b = m.group(1).lower().replace("gray", "grey"), m.group(m.lastindex).lower().replace("gray", "grey")
        if a != b:
            return True
    return False


def base_colors(text):
    """The base colors a text names: "Black ...; White ..." -> {"black", "white"}."""
    found = re.findall(r"\b(black|white|silver|grey|gray)\b", text or "", re.I)
    return {"grey" if f.lower() == "gray" else f.lower() for f in found}


# ---------- dimensions: without stand ----------

WITHOUT_STAND = r"without (the )?(stand|base)|w/o (stand|base)|no stand|head only|monitor only|panel only"
WITH_STAND = r"\bwith (the )?(stand|base)\b|\b(lowest|highest) position\b"  # positions: height-adjustable stand (VR, 2026-12-07)


# D121: the same two in other languages. "Dimensioni senza base", "ohne Standfuß", "スタンドなし"
STAND = (r"(?:stand)?fu(?:ß|ss)|ständer|sockel|base|supporto|piedistallo|pied|socle|support|soporte|peana|pie|"
         r"voet|standaard|suporte|podstaw\w*|stopy")
ARTICLE = r"(?:(?:den|der|dem|la|le|lo|il|el|de|het|o|a)\s+|l')?"
WITHOUT_OTHER = rf"\b(?:ohne|senza|sans|sin|zonder|sem|bez)\s+{ARTICLE}(?:{STAND})\b|スタンド(?:なし|を?除く|(?:を|は)?含まず|(?:を|は)?含まない)"
WITH_OTHER = rf"\b(?:mit|inkl\.?|con|avec|met|com|ze?)\s+{ARTICLE}(?:{STAND})\b|スタンド(?:あり|付き?|を?含む|装着)"


def _with_other(english, other):
    return f"{english}|{other}" if fixes.on("other_languages") else english


def says_without_stand(quote):
    """True only if the quote clearly gives the size without stand (VR, 2026-12-06).

    "with stand", both, or neither = unclear, so the value is not used.
    """
    text = _squash(quote)
    return bool(re.search(_with_other(WITHOUT_STAND, WITHOUT_OTHER), text)) \
        and not re.search(_with_other(WITH_STAND, WITH_OTHER), text)


def without_stand_row(quote):
    """The part of the quote after "without stand", up to the next ';', '|' or line break.

    "544.3 x 374.5 x 213.9; Without stand: 544.3 x 322.2 x 53.3" -> "without stand: 544.3 x 322.2 x 53.3"
    """
    match = re.search(_with_other(WITHOUT_STAND, WITHOUT_OTHER), quote or "", re.I)
    if not match:
        return ""
    return re.split(r"[;|\n]", quote[match.start():], maxsplit=1)[0]


def dimensions_from_stand_row(value, quote):
    """False if the quote holds a readable without-stand row and the value is not that row (VR, 2026-12-07).

    A quote can hold both rows ("...213.9; Without stand: ...53.3"); the value must come from the second.
    When the row has no three readable numbers, the check can't tell, so it passes.
    """
    row = without_stand_row(quote)
    first_digit = re.search(r"\d", row)
    numbers = row[first_digit.start():] if first_digit else ""   # drop the label: "(in.)" is not a value unit
    row_value = normalize("dimensions", with_quote_unit("dimensions", numbers, quote)) if numbers else None
    if row_value is None:
        return True
    return normalize("dimensions", with_quote_unit("dimensions", value, quote)) == row_value


# ---------- resolution ----------

ASPECT_RATIO = r"aspect\s*ratio\W{0,5}(\d{1,2})\s*:\s*(\d{1,2})\b"
PIXEL_PAIR = r"\d{3,5}\s*[x×*]\s*\d{3,5}"


def fits_aspect_ratio(resolution, source_text, tolerance=0.05):
    """False if the source states an aspect ratio and the resolution's shape doesn't fit it (VR, 2026-12-07).

    MSI MAG241CR's datasheet says "Aspect Ratio 16:9" and "1920 x 1080" in its table, and
    "21:9 3840 x 1600" in a paragraph copied from another model. 21:9 is a rounded name
    (3440 x 1440 is 2.39, not 2.33), hence the 5% tolerance. No stated ratio: passes.
    """
    ratio = re.search(ASPECT_RATIO, source_text or "", re.I)
    pixels = re.fullmatch(r"(\d+)x(\d+)", resolution or "")
    if not ratio or not pixels or int(ratio.group(2)) == 0:
        return True
    stated = int(ratio.group(1)) / int(ratio.group(2))
    shape = int(pixels.group(1)) / int(pixels.group(2))
    return abs(shape - stated) / stated <= tolerance


def names_other_resolution(quote, resolution):
    """True if the quote names pixel numbers and none of them is this product's resolution (VR, 2026-12-08).

    Break-it: a sibling row "FHD 1920 x 1080 @ 144Hz" pasted next to the real "2560 x 1440 @ 60Hz"
    made the model take 144 as the refresh rate. A dual-mode quote ("160Hz at 3840 x 2160,
    320Hz at 1920 x 1080") names the product's own resolution too, so it passes.
    No pixel numbers in the quote, or no resolution found: the check can't tell, so it passes.
    """
    named = {normalize("resolution", m) for m in re.findall(PIXEL_PAIR, quote or "")}
    named.discard(None)
    return bool(resolution) and bool(named) and resolution not in named


# ---------- ports ----------

PORT_WORDS = {  # words that name each port type in text
    "HDMI": r"hdmi",
    "DP": r"displayport|display port|\bdp\b",
    "USB-C": r"usb[- ]?c\b|type[- ]?c\b",
    "USB-A": r"usb[- ]?a\b|usb type[- ]?a|usb \d(\.\d)?|usb hub|usb ports?|usb downstream",
    "USB-C up": r"(usb[- ]?c\b|type[- ]?c\b).*up[- ]?stream|up[- ]?stream.*(usb[- ]?c\b|type[- ]?c\b)",
    "USB-B up": r"usb[- ]?b\b|type[- ]?b\b",
    "Thunderbolt": r"thunderbolt",
    "VGA": r"vga|d-sub",
    "DVI": r"dvi",
    "Audio": r"audio|headphone|3\.5 ?mm|line[- ]out|earphone",
}

NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
                "single": 1, "dual": 2, "twin": 2}


def _downstream_numbers(text):
    """Numbers written right before 'downstream': '4 downstream', '4 x usb 3.0 downstream'."""
    return {int(n) for n in re.findall(r"(?<![\d.])(\d+)\s*(?:x\s*)?(?:[a-z0-9 .-]{0,20}?\s)?downstream", text)}


def _port_text(quote):
    """The quote as the port rules read it. D121: "2DP" and "USB3.0" get their missing space,
    Japanese and other headphone and down/upstream words become the English ones."""
    text = _squash(quote)
    if fixes.on("port_words"):
        text = re.sub(r"(?<![\d.])(\d)(?=(?:dp|hdmi|vga|dvi|usb|displayport)(?![a-z]))", r"\1 ", text)
        text = re.sub(r"\busb(?=\d)", "usb ", text)
    if fixes.on("other_languages"):
        text = text.replace("\xad", "")   # a soft hyphen: a line-break hint, not a letter
        for pattern, word in [(r"ダウンストリーム", " downstream "), (r"アップストリーム", " upstream "),
                              (r"kopfhörer|casque|cuffi[ae]|auricular(?:es)?|hoofdtelefoon|słuchawk\w*|"
                               r"ヘッド(?:ホン|フォン)|イヤ(?:ホン|フォン)", " headphone ")]:
            text = re.sub(pattern, word, text)
    return text


def port_kind(port_type, quote):
    """D121: the quote decides the type. The reader filed "D-Sub 1 EA" under DVI; D-Sub is VGA.

    Only when the quote does not name the reader's type and names exactly one other. An upstream
    port is left alone: which plug it has is not in the word.
    """
    text = _port_text(quote)
    if not fixes.on("port_words") or re.search(PORT_WORDS[port_type], text) or re.search(r"up[- ]?stream", text):
        return port_type
    named = [kind for kind, words in PORT_WORDS.items() if re.search(words, text)]
    return named[0] if len(named) == 1 else port_type


# D122: a monitor has one of these or none (dev answer key: VGA 55 of 55, audio 20 of 20), so naming
# it is enough. HDMI is 2 or 3 in 31 of 72, DP 2 in 4 of 57: those still need a number (D26).
ALWAYS_ONE = {"VGA": r"\bvga\b|d-sub", "Audio": r"headphone|earphone|line[- ]out|audio (?:jack|out)"}
NOT_THERE = r"\b(?:no|none|nein|non|nee|without|ohne|not|cable|adapter|optional)\b|kabel"


def named_once(port_type, quote):
    """The quote names a VGA or headphone port, with no number and no "no"."""
    text = _port_text(quote)
    if not fixes.on("always_one") or port_type not in ALWAYS_ONE or not re.search(ALWAYS_ONE[port_type], text):
        return False
    text = re.sub(r"\d+[- ]?pin|\d[.,]\d ?mm", " ", text)
    return not re.search(NOT_THERE, text) and not re.search(r"(?<![\d.])\d+(?![\d.])", text) \
        and not any(re.search(rf"\b{w}\b", text) for w in NUMBER_WORDS)


def port_from_quote(port_type, count, quote):
    """True if the quote names this port type and, if a count is given, states it."""
    text = _port_text(quote)
    if not re.search(PORT_WORDS[port_type], text):
        return False
    if count is None:
        return True
    if port_type in ("USB-A", "USB-C") and re.search(r"up[- ]?stream", text):
        # USB-A and USB-C count downstream ports only (VR, 2026-12-06 and 2026-12-07):
        # the upstream port goes to the computer and has its own type.
        # The count must be the stated downstream number.
        return count in _downstream_numbers(text)
    # whole numbers only: skips version numbers like "HDMI 2.0"
    numbers = {int(n) for n in re.findall(r"(?<![\d.])(\d+)(?![\d.])", text)}
    numbers |= {n for word, n in NUMBER_WORDS.items() if re.search(rf"\b{word}\b", text)}
    return count in numbers or (count == 1 and named_once(port_type, quote))   # "HDMI and DP inputs" states no count: the model should say none


# ---------- page doubt and unitless sizes (Claude's rules, handed over by VR 2026-12-15) ----------

DOUBT = "page also names"   # start of the conflict note that makes a value "low" (confidence.py)
HZ = r"(?<![\d.\-/])(\d{2,3})\s*hz\b(?!\s*[-/–]\s*\d)"   # a single rate, not a range ("48-75 Hz") or "50/60Hz"


RANGE_HZ = r"\d{2,3}\s*(?:hz)?\s*(?:-|–|~|\bto\b|\ba\b|\bbis\b|\bdo\b)\s*\d{2,3}\s*hz"


def page_doubt(field, value, source_text):
    """A note when the page states other refresh rates than the one taken (D45 option 2).

    Honest pages are caught too (dual mode, 60 Hz on HDMI and 144 Hz on DP): the value is
    kept but made "low", so the product goes to review. Mains frequency (50, 60 Hz in a
    "50/60Hz" power line) and ranges are not counted.
    """
    if field != "refresh_rate" or not source_text:
        return None
    text = re.sub(RANGE_HZ, " ", source_text, flags=re.I)   # "56 - 76 Hz", "48 bis 75 Hz", "50 a 75 Hz"
    rates = {int(n) for n in re.findall(HZ, text, re.I)} - {50}
    try:
        ours = int(float(value))
    except (TypeError, ValueError):
        return None
    others = sorted(r for r in rates if r != ours and r >= 48)
    return f"{DOUBT} {', '.join(str(r) for r in others)} Hz" if others else None


SIZE_WORDS = r"(?:diagonal|screen\s*size|display\s*size|viewable\s*size)"


def unitless_value(field, value, quote, source_text):
    """iiyama "Diagonal 21.5" with the unit only in the table heading: read as inches, if safe.

    Only when the quote is a size word plus the number, the page writes other sizes in
    inches, and the page never gives the screen size in cm (54.6 cm read as inches would
    be wrong).
    """
    if field != "screen_size":
        return None
    m = re.search(SIZE_WORDS + r"[^\d]{0,15}?(\d{2}(?:[.,]\d)?)\s*$", (quote or "").strip(), re.I)
    if not m:
        return None
    number = float(m.group(1).replace(",", "."))
    if fixes.on("size_in_quote"):   # D121: the reader adds the inch mark itself: 43"
        value = re.sub(r"\s*(?:\"|''|”|″|-?inch(?:es)?|zoll)\s*$", "", value or "", flags=re.I)
    try:
        if abs(number - float(value)) > 0.05:
            return None
    except (TypeError, ValueError):
        return None
    page = source_text or ""
    inches_elsewhere = re.search(r"\d\s*(?:\"|”|inch|-in\b|\bin\b)", page, re.I)
    size_in_cm = re.search(SIZE_WORDS + r"[^\n]{0,30}?\d\s*cm\b", page, re.I)
    return number if inches_elsewhere and not size_in_cm else None


# ---------- the hooks ----------

UP_TO = r"\bup\s*to\b"


def quote_check(field, value, quote):
    if field == "resolution" and re.search(UP_TO, quote or "", re.I):
        # D60 (VR, 2026-12-14): "up to 4K" is a claim about what the screen accepts, not its
        # resolution (the 4B filled 3840x2160 for a 1920x1080 Acer). The prompt asks the model to
        # ignore it; this check makes sure.
        return "rejected", "resolution: quote is an \"up to\" claim"
    if field == "color":
        value, quote = english_colors(value), english_colors(quote)   # D121
    if field == "color" and not names_a_color(value):
        return "rejected", "color: value is not a color"
    if field == "color" and len(base_colors(quote)) > 1:
        # VR, 2026-12-06/07: the quote names several colors (versions on one page, or two-tone).
        # The text can't say which one this product is: fill nothing, send to review.
        return "partial", "color: quote names several colors"
    if field == "color" and two_colors(quote):
        # two-tone ("Black/Blue"): which color is the product's? fill nothing, send to review
        return "partial", "color: quote names two colors"
    return None


def value_check(field, value, quote, normalized, source_text):
    plausible = CATEGORY.fields[field].get("plausible")
    if plausible and isinstance(normalized, (int, float)) and not plausible[0] <= normalized <= plausible[1]:
        return "rejected", f"{field}: {normalized} is outside {plausible[0]} to {plausible[1]}"
    if field == "dimensions":
        if not says_without_stand(quote):   # VR, 2026-12-06: unclear = blank and flagged
            return "rejected", "dimensions: quote does not clearly say without stand"
        if not dimensions_from_stand_row(value.strip() or quote, quote):   # empty: read from the quote (D121)
            return "rejected", "dimensions: value is not the without-stand row of the quote"
    if field == "resolution" and not fits_aspect_ratio(normalized, source_text):
        return "rejected", "resolution: does not fit the aspect ratio the text states"
    if field == "panel_type" and normalized == "other":
        return "not_found", "panel_type: not one of IPS, VA, TN, OLED (left empty)"   # VR, 2026-12-07
    return None


def count_supported(field, kind, count, quote):
    return port_from_quote(kind, count, quote)


def cross_checks(out):
    if out["refresh_rate_value"] and names_other_resolution(out["refresh_rate_evidence"], out["resolution_value"]):
        # VR, 2026-12-08: the refresh rate belongs to another resolution, likely another model
        return [("refresh_rate", "refresh_rate: quote names a different resolution")]
    return []


def weak_quote(field, quote):
    # rule 2: a resolution given as a name (Full HD, 4K) instead of pixel numbers
    return field == "resolution" and not re.search(PIXEL_PAIR, quote or "")
