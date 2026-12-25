"""Do two values of one field say the same thing? (Phase 6, D111 and D112, VR's rule)

  same_value()  two pages: sizes may differ by 1% or half a unit, exact specs must match
  near_title()  the seller's title against a page: the same, or within the title's own rounding
  far_apart()   two sizes too different for rounding: perhaps another product

Values are in the field's one unit by the time they get here.
"""

import re

from enrichment.category import CATEGORY

TOLERANCE = 0.01     # sizes within 1% are the same (VR: 1 to 2%); to be tuned on the old 40
SMALL = 0.5          # or within half a unit, for small numbers: the grader's own line
FAR = 0.05           # more than 5% apart: the grader calls that wrong, not a near miss


def _close(a, b, small=SMALL):
    return abs(a - b) <= max(small, TOLERANCE * max(abs(a), abs(b)))


def _is_size(field):
    spec = CATEGORY.fields[field]
    return spec["type"] == "number" and not spec.get("exact")


def same_value(field, a, b):
    """Exact on purpose: resolution, words (already mapped to one wording, so "same meaning" is
    "same word"), and number fields marked `exact = true` in the category's settings."""
    if a == b:
        return True
    spec = CATEGORY.fields[field]
    if spec["type"] == "number":
        return _is_size(field) and _close(float(a), float(b))
    if spec["type"] == "size3d":
        pairs = zip(a.split(" x "), b.split(" x "))
        return all(_close(float(x), float(y), spec.get("tolerance", SMALL)) for x, y in pairs)
    if spec["type"] == "counts":   # a port type one page leaves out is not a disagreement
        x, y = (dict(part.split(":") for part in v.split("; ")) for v in (a, b))
        return all(x[kind] == y[kind] for kind in x.keys() & y.keys())
    return a.strip().lower() == b.strip().lower()


def _title_rounding(field, title_value, quote):
    """Half of the last digit the title gives, in the field's unit: 30 in -> 0.5 in = 1.27 cm;
    11.5 in -> 0.127 cm. 0 when the number behind the value can't be found in the quote."""
    for unit in CATEGORY.fields[field].get("units", []):
        scale = unit.get("multiply", 1) / unit.get("divide", 1)
        for number in re.findall(r"\d+(?:\.\d+)?", quote or ""):
            if abs(float(number) * scale - float(title_value)) <= 0.051:   # values are rounded to 0.1
                decimals = len(number.partition(".")[2])
                return 0.5 * 10 ** -decimals * scale
    return 0.0


def near_title(field, title_value, quote, page_value):
    """The title's value and the page's say the same: 1%, or the title's rounding, whichever is looser."""
    if same_value(field, title_value, page_value):
        return True
    if not _is_size(field):
        return False
    return abs(float(title_value) - float(page_value)) <= _title_rounding(field, title_value, quote) + 0.05


def far_apart(field, a, b):
    """Two sizes more than 5% apart. Other fields never count: a wrong color is not another product."""
    return _is_size(field) and abs(float(a) - float(b)) > max(SMALL, FAR * max(abs(float(a)), abs(float(b))))
