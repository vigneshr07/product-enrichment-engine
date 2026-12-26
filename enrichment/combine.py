"""Values from several pages about one product -> one row (Phase 6, D111, VR's rule).

Shared by both versions (D102). For each field, when two pages give different values:

  1. Same product?      A page that is not provably our exact product (its model number, or a
                        strong name match when we have no number) does not get a say against
                        one that is. Its value is noted, not counted as a disagreement.
  2. Really different?  compare.same_value(): sizes may differ a little, exact specs may not.
  3. Brand page wins    Its value goes in, marked "conflict", medium at most, sent to review.
                        Two of the brand's own pages disagree: the best match goes in, low.
  4. No brand page      (or a size far from our title's, D112.) The field is "unsettled": the caller should keep looking, up to
                        MAX_PAGES. The best page's value goes in meanwhile, low, sent to review.

A field only one page has is simply taken from that page: that is no disagreement. But when no
page with a value for it is surely our product, the value is kept, low, sent to review, and the
field is unsettled (D120): a US undershirt 3-pack once filled three blanks of our T-shirt. A
value the seller's own text gives too is not in doubt.
Not here yet: a value whose page names no size (D108), a box size read as the product's size.
Import this module only after the category is set, like steps.py.
"""

from enrichment import matching as mt
from enrichment import page_tier as pt
from enrichment import fixes, steps
from enrichment.category import CATEGORY
from enrichment.compare import same_value
from enrichment.extract import FIELD_COLUMNS
from enrichment.normalize import FIELDS

MAX_PAGES = 5        # pages opened per product, in total (VR)


def _brand(page):
    return page["kind"] == "brand site"


def _sure(entry):
    """Surely our exact product: the page proves it, and no size on it is far from our title's (D112)."""
    page, _, out = entry
    return page.get("exact", False) and not _far(out)


def _far(out):
    """Sizes far from the title's (D112): the page may be another product, so keep looking."""
    return [f for f in FIELDS if steps.FAR_NOTE in out.get(f"{f}_reason", "")]


UNSURE_NOTE = "only on a page that may be another product (note)"


def _mark_unsure(out, field, entry, text_out):
    """D120: True when this field's value rests on a page that is not surely our product."""
    if not fixes.on("unsure_page") or _sure(entry) or CATEGORY.type_of(field) == "brand" or \
            not out.get(f"{field}_value") or out.get(f"{field}_source") != "page":
        return False
    ours, value = text_out.get(f"{field}_value"), out[f"{field}_value"]
    if ours and (ours == value if CATEGORY.type_of(field) == "counts" else same_value(field, ours, value)):
        return False   # the seller says so too
    out[f"{field}_confidence"] = "low"
    out[f"{field}_reason"] = "; ".join(filter(None, [out.get(f"{field}_reason", ""), f"{field}: {UNSURE_NOTE}"]))
    return True


def _rank(entry):
    """Who is believed first: our exact product, then the brand's own page, then a page whose sizes
    fit our title, then a page we downloaded ourselves before a third party's copy (6b, test only),
    then the best match."""
    page, sure = entry[0], _sure(entry)
    return (sure, sure and _brand(page), not _far(entry[2]), not page.get("copy"),
            page["score"] * mt.TRUST[page["kind"]])


ADDED_NOTE = "read by other pages too"


def _add_missing_kinds(out, field, winner, others):
    """6b: kinds (port types) the winning page does not give at all are taken from the next pages,
    best first. Dell's own page for the U2723QE kept only "USB-A:4; Audio:1" after our checks; two
    other pages of the same monitor listed HDMI and DisplayPort too, and those were lost. A kind the
    winner does give is never changed here: a different count is a disagreement, settled below.
    The field is marked and set to low, so the product always goes to review (D127)."""
    mine = dict(part.split(":") for part in out[f"{field}_value"].split("; ") if ":" in part)
    added = {}
    for page, _, entry in others:
        for part in (entry.get(f"{field}_value") or "").split("; "):
            kind, _, count = part.partition(":")
            if count and kind not in mine and kind not in added:
                added[kind] = (count, steps.host(page["url"]))
    if not added:
        return
    mine.update({kind: count for kind, (count, _) in added.items()})
    out[f"{field}_value"] = "; ".join(f"{t}:{mine[t]}" for t in CATEGORY.fields[field]["types"] if t in mine)
    note = f"{field}: {ADDED_NOTE}: " + ", ".join(f"{k}:{c} ({h})" for k, (c, h) in added.items()) + " (note)"
    out[f"{field}_reason"] = "; ".join(filter(None, [out.get(f"{field}_reason", ""), note]))
    out[f"{field}_confidence"] = "low"   # D127 (VR): put together from two pages, so always reviewed


def _say(entries, field):
    return ", ".join(f"{out[f'{field}_value']} ({steps.host(page['url'])})" for page, _, out in entries)


def combine_pages(row_out, read):
    """(the product's row, unsettled fields). read: [(page from check_page, its read_values row)].

    With one page this is exactly steps.add_values. Levels and review reasons are set here;
    confidence.review_by_level still runs after it, as in the fixed pipeline.
    """
    good = [r for r in read if r[1]["overall_status"] != "error"] or read[:1]
    entries = [(page, page_out, steps.add_values(dict(row_out), page_out, page)) for page, page_out in good]
    entries.sort(key=_rank, reverse=True)
    out, unsettled = dict(entries[0][2]), []   # a copy: _sure() still reads the page's own row
    if len(entries) == 1:
        far = _far(out)
        return out, far + [f for f in FIELDS if f not in far and _mark_unsure(out, f, entries[0], row_out)]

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
        sure = _sure(winner)
        if fixes.on("fuller_counts") and CATEGORY.type_of(field) == "counts":
            _add_missing_kinds(out, field, winner, [e for e in have[1:] if _sure(e) or not sure])
        against = [e for e in differ if _sure(e)] if sure else \
            [e for e in differ if _far(winner[2]) or not _far(e[2])]   # far from the title: no say either
        ignored = [e for e in differ if e not in against]
        if ignored:
            note = f"{field}: ignored, not surely our product: {_say(ignored, field)} (note)"
            out[f"{field}_reason"] = "; ".join(filter(None, [out[f"{field}_reason"], note]))
        if not against:
            if _mark_unsure(out, field, winner, row_out):
                unsettled.append(field)
            continue
        brand_wins = sure and _brand(winner[0])
        settled = brand_wins and not any(_brand(e[0]) for e in against)
        old = out[f"{field}_conflict"]
        out[f"{field}_conflict"] = "; ".join(filter(None, [old, f"other pages: {_say(against, field)}"]))
        out[f"{field}_status"] = "conflict"   # flag() sends it to review
        if not (settled and out[f"{field}_confidence"] in ("high", "medium")):
            out[f"{field}_confidence"] = "low"
        elif ADDED_NOTE not in out[f"{field}_reason"]:
            out[f"{field}_confidence"] = "medium"
        if not brand_wins:
            unsettled.append(field)

    for column in ("seconds", "prompt_tokens", "answer_tokens"):   # the cost of all pages read
        out[column] = round(sum(float(e[1].get(column) or 0) for e in entries), 1) or ""
    pt.flag(out, [steps.page_note(p) for p, _, _ in entries])
    return out, unsettled + [f for f in _far(out) if f not in unsettled]


def keep_looking(unsettled, pages_opened):
    """Rule 4: open another page while something is unsettled and the limit is not reached."""
    return bool(unsettled) and pages_opened < MAX_PAGES
