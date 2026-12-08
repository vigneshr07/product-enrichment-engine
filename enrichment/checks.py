"""Checks on the model's answer that code can verify (docs/phase1-extraction-design.md, steps 6 and 7).

- find_source: which input column the quote really comes from (evidence check).
- value_from_quote: is the value actually what the quote says?

The model's own claims are never trusted; everything here is re-checked
against the input text. Checks that only make sense for one category
live in that category's rules.py.
"""

import re

from enrichment.category import CATEGORY
from enrichment.evidence import _squash, evidence_found
from enrichment.normalize import normalize

# Columns the quote may come from, in trust order (spec section 4: name before description).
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
    value_norm = normalize(field, with_quote_unit(field, value, quote))
    value_in_quote = bool(_squash(value)) and _squash(value) in _squash(quote)
    if value_norm is None and value_in_quote:
        value_norm = normalize(field, quote)   # e.g. value "27" from quote "27-inch"
    if value_norm is None:
        return None                             # not a readable value
    if value_in_quote or normalize(field, quote) == value_norm:
        return value_norm
    return None
