"""Values from several pages about one product -> one row (Phase 6, D111, VR's rule).

Shared by both versions (D102). For each field, when two pages give different values:

  1. Same product?      A page that is not provably our exact product (its model number, or a
                        strong name match when we have no number) does not get a say against
                        one that is. Its value is noted, not counted as a disagreement.
  2. Really different?  same_value(): sizes may differ a little, exact specs may not.
  3. Brand page wins    Its value goes in, marked "conflict", medium at most, sent to review.
                        Two of the brand's own pages disagree: the best match goes in, low.
  4. No brand page      The field is "unsettled": the caller should keep looking, up to
                        MAX_PAGES. The best page's value goes in meanwhile, low, sent to review.

A field only one page has is simply taken from that page: that is no disagreement.
Not here yet: a value whose page names no size (D108), a box size read as the product's size.
Import this module only after the category is set, like steps.py.
"""

from enrichment import matching as mt
from enrichment import page_tier as pt
from enrichment import steps
from enrichment.category import CATEGORY
from enrichment.extract import FIELD_COLUMNS
from enrichment.normalize import FIELDS

MAX_PAGES = 5        # pages opened per product, in total (VR)
TOLERANCE = 0.01     # sizes within 1% are the same (VR: 1 to 2%); to be tuned on the old 40
SMALL = 0.5          # or within half a unit, for small numbers: the grader's own line


def _close(a, b, small=SMALL):
    return abs(a - b) <= max(small, TOLERANCE * max(abs(a), abs(b)))


def same_value(field, a, b):
    """Two values of one field that say the same thing. Units are already converted by then.

    Exact on purpose: resolution, words (already mapped to one wording, so "same meaning" is
    "same word"), and number fields marked `exact = true` in the category's settings.
    """
    if a == b:
        return True
    spec = CATEGORY.fields[field]
    if spec["type"] == "number":
        return not spec.get("exact") and _close(float(a), float(b))
    if spec["type"] == "size3d":
        pairs = zip(a.split(" x "), b.split(" x "))
        return all(_close(float(x), float(y), spec.get("tolerance", SMALL)) for x, y in pairs)
    if spec["type"] == "counts":   # a port type one page leaves out is not a disagreement
        x, y = (dict(part.split(":") for part in v.split("; ")) for v in (a, b))
        return all(x[kind] == y[kind] for kind in x.keys() & y.keys())
    return a.strip().lower() == b.strip().lower()


def _brand(page):
    return page["kind"] == "brand site"


def _rank(page):
    """Who is believed first: our exact product, then the brand's own page, then the best match."""
    exact = page.get("exact", False)
    return exact, exact and _brand(page), page["score"] * mt.TRUST[page["kind"]]


def _say(entries, field):
    return ", ".join(f"{out[f'{field}_value']} ({steps.host(page['url'])})" for page, _, out in entries)


def combine_pages(row_out, read):
    """(the product's row, unsettled fields). read: [(page from check_page, its read_values row)].

    With one page this is exactly steps.add_values. Levels and review reasons are set here;
    confidence.review_by_level still runs after it, as in the fixed pipeline.
    """
    good = [r for r in read if r[1]["overall_status"] != "error"] or read[:1]
    good = sorted(good, key=lambda r: _rank(r[0]), reverse=True)
    entries = [(page, page_out, steps.add_values(dict(row_out), page_out, page)) for page, page_out in good]
    out, unsettled = entries[0][2], []
    if len(entries) == 1:
        return out, unsettled

    for field in FIELDS:
        have = [e for e in entries if pt.from_this_page(field, e[2], e[1])]
        if not have:   # nothing quoted: keep a "no" read from the brand page's silence (say_no), if any
            have = [e for e in entries if e[2].get(f"{field}_value") and e[2].get(f"{field}_source") == "page"][:1]
        if not have:
            continue
        winner = have[0]
        for column in FIELD_COLUMNS:
            out[f"{field}_{column}"] = winner[2].get(f"{field}_{column}", "")
        differ = [e for e in have[1:] if not same_value(field, winner[2][f"{field}_value"], e[2][f"{field}_value"])]
        sure = winner[0].get("exact", False)
        against = [e for e in differ if e[0].get("exact", False)] if sure else differ
        ignored = [e for e in differ if e not in against]
        if ignored:
            note = f"{field}: ignored, not surely our product: {_say(ignored, field)} (note)"
            out[f"{field}_reason"] = "; ".join(filter(None, [out[f"{field}_reason"], note]))
        if not against:
            continue
        brand_wins = sure and _brand(winner[0])
        settled = brand_wins and not any(_brand(e[0]) for e in against)
        old = out[f"{field}_conflict"]
        out[f"{field}_conflict"] = "; ".join(filter(None, [old, f"other pages: {_say(against, field)}"]))
        out[f"{field}_status"] = "conflict"   # flag() sends it to review
        if not (settled and out[f"{field}_confidence"] in ("high", "medium")):
            out[f"{field}_confidence"] = "low"
        else:
            out[f"{field}_confidence"] = "medium"
        if not brand_wins:
            unsettled.append(field)

    for column in ("seconds", "prompt_tokens", "answer_tokens"):   # the cost of all pages read
        out[column] = round(sum(float(e[1].get(column) or 0) for e in entries), 1) or ""
    pt.flag(out, [f"page: {p['kind']} score {p['score']}: {p['url']}" for p, _, _ in entries])
    return out, unsettled


def keep_looking(unsettled, pages_opened):
    """Rule 4: open another page while something is unsettled and the limit is not reached."""
    return bool(unsettled) and pages_opened < MAX_PAGES
