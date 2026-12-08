"""Checks on the model's answer that code can verify (extraction spec steps 6 and 7).

- find_source: which input column the quote really comes from (evidence check).
- value_from_quote: is the value actually what the quote says?
- port_from_quote: the same check for one port entry.

The model's own claims are never trusted; everything here is re-checked
against the input text.
"""

import re

from enrichment.evidence import _squash, evidence_found
from enrichment.normalize import normalize

# Columns the quote may come from, in trust order (spec section 4: name before description).
SOURCE_COLUMNS = ["name", "description", "model_number", "brand", "page"]  # page: manufacturer page (Phase 2)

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


# A color value must name a color. "Glossy finish" or "Metal" are not colors,
# even though the normalizer would map them to "other".
COLOR_WORDS = (r"\b(black|white|silver|grey|gray|red|blue|green|gold|pink|purple|beige|"
               r"brown|yellow|orange|bronze|cream|ivory|titanium|graphite|charcoal|"
               r"champagne|rose)\b")


def names_a_color(value):
    return bool(re.search(COLOR_WORDS, value or "", re.I))


def base_colors(text):
    """The base colors a text names: "Black ...; White ..." -> {"black", "white"}."""
    found = re.findall(r"\b(black|white|silver|grey|gray)\b", text or "", re.I)
    return {"grey" if f.lower() == "gray" else f.lower() for f in found}


def find_source(quote, row):
    """The first input column that contains the quote, or None (= not in the text)."""
    for column in SOURCE_COLUMNS:
        if evidence_found(quote, row.get(column)):
            return column
    return None


QUOTE_UNITS = {"mm": r"\bmm\b", "cm": r"\bcm\b", "in": r"\(in\.?\)|\binch(es)?\b|\d\s*\""}


def _with_quote_unit(field, value, quote):
    """Dimensions written without a unit take the unit of their quote, if it names one kind.

    "24.2 x 14.6 x 2.7" from "Without Stand (in.): 24.2 x 14.6 x 2.7" is inches, not cm.
    A quote naming two kinds (mm and inches) is left alone.
    """
    if field != "dimensions" or re.search(r"mm|cm|in|\"", value or "", re.I):
        return value
    units = [u for u, pattern in QUOTE_UNITS.items() if re.search(pattern, quote or "", re.I)]
    return f"{value} {units[0]}" if len(units) == 1 else value


def value_from_quote(field, value, quote):
    """The normalized value if the quote supports it, else None.

    Supported means either the value is written inside the quote
    ("165Hz" in "144Hz, 165Hz OC") or both normalize to the same thing
    ("2560 x 1440" vs "2560x1440").
    """
    value_norm = normalize(field, _with_quote_unit(field, value, quote))
    value_in_quote = bool(_squash(value)) and _squash(value) in _squash(quote)
    if value_norm is None and value_in_quote:
        value_norm = normalize(field, quote)   # e.g. value "27" from quote "27-inch"
    if value_norm is None:
        return None                             # not a readable value
    if value_in_quote or normalize(field, quote) == value_norm:
        return value_norm
    return None


WITHOUT_STAND = r"without (the )?(stand|base)|w/o (stand|base)|no stand|head only|monitor only|panel only"
WITH_STAND = r"\bwith (the )?(stand|base)\b|\b(lowest|highest) position\b"  # positions: height-adjustable stand (VR, 2026-12-07)


def says_without_stand(quote):
    """True only if the quote clearly gives the size without stand (VR, 2026-12-06).

    "with stand", both, or neither = unclear, so the value is not used.
    """
    text = _squash(quote)
    return bool(re.search(WITHOUT_STAND, text)) and not re.search(WITH_STAND, text)


def without_stand_row(quote):
    """The part of the quote after "without stand", up to the next ';', '|' or line break.

    "544.3 x 374.5 x 213.9; Without stand: 544.3 x 322.2 x 53.3" -> "without stand: 544.3 x 322.2 x 53.3"
    """
    match = re.search(WITHOUT_STAND, quote or "", re.I)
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
    row_value = normalize("dimensions", _with_quote_unit("dimensions", numbers, quote)) if numbers else None
    if row_value is None:
        return True
    return normalize("dimensions", _with_quote_unit("dimensions", value, quote)) == row_value


ASPECT_RATIO = r"aspect\s*ratio\W{0,5}(\d{1,2})\s*:\s*(\d{1,2})\b"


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


PIXEL_PAIR = r"\d{3,5}\s*[x×*]\s*\d{3,5}"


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


def _downstream_numbers(text):
    """Numbers written right before 'downstream': '4 downstream', '4 x usb 3.0 downstream'."""
    return {int(n) for n in re.findall(r"(?<![\d.])(\d+)\s*(?:x\s*)?(?:[a-z0-9 .-]{0,20}?\s)?downstream", text)}


def port_from_quote(port_type, count, quote):
    """True if the quote names this port type and, if a count is given, states it."""
    text = _squash(quote)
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
    return count in numbers   # "HDMI and DP inputs" states no count: the model should say none
