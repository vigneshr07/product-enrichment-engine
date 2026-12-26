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

Review by level (VR, 2026-12-08, Phase 3 step 4), on top of the existing flags
(conflict, partial, page errors), which still send a product to review:
  low     any low value sends the product to review, every time
  medium  a sample: a product with a medium value goes to review MEDIUM_SAMPLE_PERCENT
          of the time. The rest is published. The sample watches the error rate.
  high    published; the existing random 10% of unflagged products still applies.
  rejected  3 or more rejected fields, or any rejected field plus a medium or low value,
          sends the product to review. 1 or 2 rejected fields alone do not (VR, 2026-12-08).
"""

import hashlib
import json
import re

from enrichment.category import CATEGORY
from enrichment import fixes
from enrichment.normalize import FIELDS, normalize

LEVELS = ["high", "medium", "low"]
MEDIUM_SAMPLE_PERCENT = 20   # VR can change this
REJECTED_LIMIT = 3           # this many rejected fields send a product to review on their own
UP_TO = r"\bup\s*to\b"
# 6b (VR, 2026-12-26): a size in the seller's title with nothing saying which side it is. Read as the
# width it was wrong for 2 of 3 bookcases ('76" Bookcase' is the height) and went out unseen. The
# value stays, at low, so the product is reviewed.
DIMENSIONS = {"width", "height", "depth"}
DIMENSION_WORD = r"wid|\bW\b|high|height|tall|\bH\b|deep|depth|\bD\b|\d\s*[x×]\s*\d"


def _added_up_types(out, field):
    """Kinds (port types) the model gave in two or more entries (the pipeline adds them up)."""
    try:
        answer = json.loads(out.get("model_answer") or "{}")
    except json.JSONDecodeError:
        return set()
    seen, twice = set(), set()
    for item in (answer.get(field) if isinstance(answer, dict) else None) or []:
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
    kind = CATEGORY.type_of(field)
    if kind == "brand":
        return "high"
    if out.get(f"{field}_conflict", "").startswith(getattr(CATEGORY.rules, "DOUBT", "\0")):
        return "low"                                                # the page names other values (2026-12-15)
    source = out.get(f"{field}_source", "")
    quote = out.get(f"{field}_evidence", "")
    if source != "page":
        if page_found:
            return "low"                                            # rule 1
        if fixes.on("title_size") and field in DIMENSIONS and not re.search(DIMENSION_WORD, quote, re.I):
            return "low"                                            # 6b: '76" Bookcase' says a size, not which one
        if re.search(UP_TO, quote, re.I):
            return "low"                                            # rule 2
        if CATEGORY.rules.weak_quote(field, quote):
            return "low"                                            # rule 2 (e.g. resolution as a name)
        return "medium"                                             # rules 3 and 4
    if out.get(f"{field}_status") == "conflict":
        return "medium"
    if "read by " in out.get(f"{field}_reason", "") and "(note)" in out.get(f"{field}_reason", ""):
        return "medium"                                             # D92: a new reading rule
    if kind == "counts" and set(normalize(field, value) or {}) & _added_up_types(out, field):
        return "medium"                                             # rule 5
    return "high"                                                   # rule 6


def add_levels(out, page_found=False):
    """Write the level of every field into its `<field>_confidence` column."""
    for field in FIELDS:
        out[f"{field}_confidence"] = level(field, out, page_found)
    return out


def in_sample(product_id, percent, salt):
    """Same answer every time for the same product. The salt keeps samples independent."""
    digest = hashlib.sha256(f"{salt}:{product_id}".encode()).hexdigest()
    return int(digest, 16) % 100 < percent


def review_by_level(out):
    """Review rule by level and rejected fields (VR, 2026-12-08). Revisit with more data.

    A rejected field (a value we removed) no longer sends a product to review on its own.
    It does when 3 or more fields are rejected (the answer looks broken), or when the
    product also has a medium or low value (a sloppy answer makes the rest shakier).
    """
    if out.get("overall_status") != "done":
        return out
    low = [f for f in FIELDS if out.get(f"{f}_confidence") == "low"]
    medium = [f for f in FIELDS if out.get(f"{f}_confidence") == "medium"]
    rejected = [f for f in FIELDS if out.get(f"{f}_status") == "rejected"]
    reasons = []
    if low:
        reasons.append("low confidence: " + ", ".join(low))
    if len(rejected) >= REJECTED_LIMIT:
        reasons.append(f"{len(rejected)} rejected fields")
    elif rejected and (low or medium):
        reasons.append("rejected field plus medium or low value")
    if not reasons and medium and in_sample(out.get("product_id", ""), MEDIUM_SAMPLE_PERCENT, "medium"):
        reasons.append(f"medium sample {MEDIUM_SAMPLE_PERCENT}%: " + ", ".join(medium))
    if reasons:
        out["needs_review"] = "true"
        out["review_reason"] = "; ".join(filter(None, [out.get("review_reason", "")] + reasons))
    return out
