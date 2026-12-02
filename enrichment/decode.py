"""Model-code decoding (extraction spec section 8). Dell only, screen size only.

Dell monitor names follow a pattern: series letters, 2 digits of size,
2 digits of year, then feature letters. S2719DGF = S series, 27", 2019.

This is a deliberate test exception to "no inferring" (spec rule 5).
It gives the MARKETED size class (24), not the actual size (23.8),
so strict scoring will count some decoded values as near misses.
That is part of what the test measures.
"""

import re

DELL_PATTERN = re.compile(r"\b(?:AW|SE|[UPSEG])(\d{2})\d{2}[A-Z]{0,4}\b")


def decode_screen_size(row):
    """(size in inches, matched code) from the title, or (None, None)."""
    if (row.get("brand") or "").strip().lower() != "dell":
        return None, None
    match = DELL_PATTERN.search((row.get("name") or "").upper())
    if not match:
        return None, None
    return float(match.group(1)), match.group(0)
