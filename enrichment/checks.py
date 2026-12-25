"""Checks on the model's answer that code can verify (docs/phase1-extraction-design.md, steps 6 and 7).

- find_source: which input column the quote really comes from (evidence check).
- value_from_quote: is the value actually what the quote says?

The model's own claims are never trusted; everything here is re-checked
against the input text. Checks that only make sense for one category
live in that category's rules.py.
"""

import re

from enrichment import fixes
from enrichment.category import CATEGORY
from enrichment.evidence import _squash, evidence_found
from enrichment.normalize import normalize

# Columns the quote may come from, in trust order (docs/requirements.md section 5: name before description).
SOURCE_COLUMNS = ["name", "description", "model_number", "brand", "page"]  # page: manufacturer page (Phase 2)


def find_source(quote, row):
    """The first input column that contains the quote, or None (= not in the text)."""
    for column in SOURCE_COLUMNS:
        if evidence_found(quote, row.get(column)):
            return column
    return None


QUOTE_UNITS = {"mm": r"\bmm\b", "cm": r"\bcm\b", "in": r"\(in\.?\)|\binch(es)?\b|\d\s*\""}


def with_quote_unit(field, value, quote):
    """Sizes written without a unit take the unit of their quote, if it names one kind.

    "24.2 x 14.6 x 2.7" from "Without Stand (in.): 24.2 x 14.6 x 2.7" is inches, not cm.
    A quote naming two kinds (mm and inches) is left alone.
    """
    if CATEGORY.type_of(field) != "size3d" or re.search(r"mm|cm|in|\"", value or "", re.I):
        return value
    units = [u for u, pattern in QUOTE_UNITS.items() if re.search(pattern, quote or "", re.I)]
    return f"{value} {units[0]}" if len(units) == 1 else value


def value_from_quote(field, value, quote):
    """The normalized value if the quote supports it, else None.

    Supported means either the value is written inside the quote
    ("165Hz" in "144Hz, 165Hz OC") or both normalize to the same thing
    ("2560 x 1440" vs "2560x1440").
    """
    if fixes.on("size_pairs"):
        # D92 finding 13: the quote is a size string ("77x147 cm", "30D x 60W x 170H cm"): the
        # value is what the string gives for this field, if the model's number is in it
        from enrichment.normalize import size_from_string
        sized = size_from_string(field, quote)
        if sized is not None:
            mine = re.findall(r"\d+(?:\.\d+)?", value or "")
            in_quote = re.findall(r"\d+(?:\.\d+)?", quote or "")
            return sized if sized != "" and mine and mine[0] in in_quote else None
    value_norm = normalize(field, with_quote_unit(field, value, quote))
    value_in_quote = bool(_squash(value)) and _squash(value) in _squash(quote)
    if value_norm is None and value_in_quote:
        value_norm = normalize(field, quote)   # e.g. value "27" from quote "27-inch"
    if value_norm is not None and (value_in_quote or normalize(field, quote) == value_norm):
        return value_norm
    if fixes.on("label_units"):
        from enrichment.normalize import USED
        found = label_unit_value(field, value, quote)
        if found is not None:
            USED.add("unit in the label")
            return found
    return plain_no(field, value, quote) or size_in_quote(field, value, quote)


NONE_WORDS = r"(?:none|no|nein|keine?r?|non|aucune?|nessun[oa]?|ningun[oa]|nee|geen|なし)"


def plain_no(field, value, quote):
    """D121: a yes/no field whose own label ends in "none": "Noise control None" is no.

    The label must hold a word of the field's name, so a "None" about something else says nothing.
    "N/A" is not a no: it can mean nobody filled it in.
    """
    from enrichment.normalize import USED
    values = {v["value"] for v in CATEGORY.fields[field].get("values", [])}
    if not fixes.on("none_is_no") or values != {"yes", "no"} or not re.fullmatch(NONE_WORDS, _squash(value)):
        return None
    label = "|".join(w for w in field.split("_") if len(w) > 3)
    if not re.search(rf"\b(?:{label})\b.{{0,25}}?[\s:•|]{NONE_WORDS}\W*$", _squash(quote)):
        return None
    USED.add("none means no")
    return "no"


def size_in_quote(field, value, quote):
    """D121: the reader quoted a W x H x D size but left the value empty. The three numbers are in
    the quote. The category's own check (without the stand) still has to accept that quote."""
    from enrichment.normalize import USED
    if not fixes.on("size_in_quote") or CATEGORY.type_of(field) != "size3d" or (value or "").strip():
        return None
    found = normalize(field, quote)
    if found is not None:
        USED.add("size in the quote")
    return found


LABEL_UNIT = r"\(\s*([^\d()]{1,12}?)\s*\)"


def label_unit_value(field, value, quote):
    """D92 finding 7: the unit is in the field's label, before the number:
    "Display Panel Size (inch) : 23.8", "Bildschirmgröße (Zoll) 27.0". The value's numbers must
    all be written after the label; read them with the label's unit."""
    if CATEGORY.type_of(field) != "number":
        return None
    m = re.search(LABEL_UNIT, quote or "")
    if not m:
        return None
    numbers = re.findall(r"\d+(?:[.,]\d+)?", value or "")
    after = re.findall(r"\d+(?:[.,]\d+)?", quote[m.end():])
    if len(numbers) != 1 or not any(_same_number(numbers[0], a) for a in after):
        return None
    return normalize(field, f"{numbers[0]} {m.group(1)}")


def _same_number(a, b):
    try:
        return abs(float(a.replace(",", ".")) - float(b.replace(",", "."))) < 1e-6
    except ValueError:
        return False
