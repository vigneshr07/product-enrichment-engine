"""The release rule: what goes out with no person, what goes to a person, what stays blank (D139).

Code decides, value by value (D136). The hosted judge releases nothing: its checked claim is one
input here. A value goes OUT with no person only when
  1. three or more sites give it and the brand's own site is not against (the trusted tier), or
  2. the judge's accepted value sits on the brand's own page, downloaded by us (not a saved copy),
     our own page check says the page is the exact product, and no page we read gives another value
     (that page included: if our reader took another value from it, a person decides).
A trusted value is held back when the judge reads another value on the brand's own page.
Everything else that has a value goes to REVIEW, also a judge's value whose quote is on the page
but which our code could not re-read from it. A field the judge could not settle is BLANK, and
its candidate values go on the review list. Port counts (type "counts") always go to a person.

Pure functions: no model, no network, no category import. The judge's status words are the ones
enrichment/hosted_judge.py uses.
"""

from enrichment import agreement

OUT, REVIEW, BLANK = "out", "review", "blank"
ACCEPTED, UNPROVEN, REJECTED, CANNOT_TELL = "accepted", "unproven", "rejected", "cannot tell"
UNREAD = "unread"
TITLE_SOURCES = ("name", "description")   # the value came from the seller's own text, not from a page

# What happens to a value that only the seller's title states when the judge cannot tell.
# True: it stays and goes to a person (D155, VR 2026-12-28). False: it is blanked like any other.
KEEP_TITLE_VALUE = True


def _result(value, route, rule, judge="", note=""):
    return {"value": value, "route": route, "rule": rule, "judge": judge, "note": note}


def decide(ours, source, agree, claim, recount, counts=False, same=None):
    """One field of one product.

    ours: the value our own rule picked ("" when none). source: where it came from ("page", "name" ...).
    agree: agreement.count(...) for ours, or None when ours is blank.
    claim: the judge's checked claim for this field, or None when the judge gave no answer
           (no call made, a declined or broken answer, the spending stop).
    recount(value): agreement.count(...) for another value, with the judge's page counted as for it.
    counts: a port-count field.
    same(a, b): are two values the same for this field (default: equal as text).
    Returns {"value", "route", "rule", "judge", "note"}.
    """
    same = same or (lambda a, b: a == b)
    if counts:
        return _result(ours, REVIEW if ours else BLANK, "port counts go to a person")
    status = claim["status"] if claim else ""
    if ours and agree and agree["tier"] == agreement.TRUSTED:
        differs = status in (ACCEPTED, UNPROVEN, UNREAD) and same and not same(claim["value"], ours)
        if differs and claim.get("kind") == agreement.BRAND:
            # the judge read another value on the brand's own page: the brand is against (D139)
            return _result(ours, REVIEW, "3 or more sites, but the judge reads another value on the brand's page",
                           status, f"the judge gives {claim['value']}")
        return _result(ours, OUT, "3 or more sites", status, f"the judge gives {claim['value']}" if differs else "")
    if claim is None:
        return _result(ours, REVIEW if ours else BLANK, "no judge answer")
    if status == ACCEPTED:
        value, found = claim["value"], recount(claim["value"])
        if found["tier"] == agreement.TRUSTED:
            return _result(value, OUT, "3 or more sites, the judge's value", status)
        if claim.get("kind") == agreement.BRAND and not claim.get("copy") and claim.get("exact") \
                and not found["sites_against"]:
            return _result(value, OUT, "the brand's own page for the exact product, no page against", status)
        return _result(value, REVIEW, "the judge's value, proof found", status)
    if status == UNPROVEN:
        return _result(claim["value"], REVIEW, "the judge's value, no proof of the exact product", status)
    if status == UNREAD:   # the quote is on the page, our code could not re-read the value: a person decides
        return _result(claim["value"], REVIEW, "the judge's value, our code could not re-read it from the quote",
                       status, claim.get("reason", ""))
    # cannot tell, or a claim that failed our checks
    tried = f"the judge tried a value that failed: {claim.get('reason', '')}" if status == REJECTED else ""
    if ours and source in TITLE_SOURCES and KEEP_TITLE_VALUE:
        return _result(ours, REVIEW, "only the seller's text states it", status, tried)
    return _result("", BLANK, "the judge could not settle it", status, tried)


def is_open(ours, agree, counts=False):
    """Does this field need the judge? Everything that is not a port count and not already trusted."""
    return not counts and not (ours and agree and agree["tier"] == agreement.TRUSTED)
