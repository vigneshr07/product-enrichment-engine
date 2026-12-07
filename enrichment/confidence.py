"""Confidence level for every filled value: high, medium or low (Phase 3).

The rules are VR's (decisions 2026-12-07, "Confidence levels, draft design"), built
from the 9 wrong dev values. Checked in this order; the first that matches wins.

  brand                                     high (copied from the input, not extracted)
  value from seller text (title, description, model number):
    1. the exact page was found, but the value still came from the text
       (the page said nothing usable about this field)                     low
    2. a name or marketing phrase: "up to ...", or a resolution
       given as a name (Full HD, 4K) instead of pixel numbers                low
    3. anything else from the text (a real number or spec word;
       screen size from text, rule 4, always lands here)                     medium
  value from the exact manufacturer page:
       text and page disagree (status conflict)                              medium
    5. a port count added up from two or more quotes                         medium
    6. otherwise                                                             high

Empty values (not found, rejected, partial) get no level.
Ports get one level for the whole field: the lowest of its port types.

A level is a ranking, not a probability. How often each level is right is measured
by the calibration table in enrichment/score.py.
"""

import json
import re

from enrichment.normalize import FIELDS, ports

LEVELS = ["high", "medium", "low"]
UP_TO = r"\bup\s*to\b"
PIXELS = r"\d{3,5}\s*[x×*]\s*\d{3,5}"


def _added_up_types(out):
    """Port types the model gave in two or more entries (the pipeline adds them up)."""
    try:
        answer = json.loads(out.get("model_answer") or "{}")
    except json.JSONDecodeError:
        return set()
    seen, twice = set(), set()
    for item in (answer.get("ports") if isinstance(answer, dict) else None) or []:
        if not (item.get("quote") or "").strip() or not item.get("count"):
            continue
        port_type = item.get("type")
        (twice if port_type in seen else seen).add(port_type)
    return twice


def level(field, out, page_found):
    """The level of one field in an output row, or "" when the field is empty.

    page_found: the exact manufacturer page was found and read (no page error).
    """
    value = out.get(f"{field}_value", "")
    if not value:
        return ""
    if field == "brand":
        return "high"
    source = out.get(f"{field}_source", "")
    quote = out.get(f"{field}_evidence", "")
    if source != "page":
        if page_found:
            return "low"                                            # rule 1
        if re.search(UP_TO, quote, re.I):
            return "low"                                            # rule 2
        if field == "resolution" and not re.search(PIXELS, quote):
            return "low"                                            # rule 2
        return "medium"                                             # rules 3 and 4
    if out.get(f"{field}_status") == "conflict":
        return "medium"
    if field == "ports" and set(ports(value) or {}) & _added_up_types(out):
        return "medium"                                             # rule 5
    return "high"                                                   # rule 6


def add_levels(out, page_found=False):
    """Write the level of every field into its `<field>_confidence` column."""
    for field in FIELDS:
        out[f"{field}_confidence"] = level(field, out, page_found)
    return out
