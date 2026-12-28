"""The hosted judge: which value is true for this exact product, from pages we already hold (D139).

One call per product. The model sees the product, the fields, what our own reader took from each
page, and the text of every page. Per field it answers with a value, the page, the exact words
that state it and the exact words that show the page means our exact product; or "cannot tell".

Nothing the model says is believed. Code checks every claim (check_claims):
  1. the page is one we hold                         -> else rejected
  2. the quote is on that page, word for word        -> else rejected
  3. the value follows from the quote                -> the reader's own checks, reused. If they fail:
       our code reads ANOTHER value from the quote   -> rejected (the quote contradicts the value)
       our code can read no value from the quote, or a field rule stopped it, and the judge's own
       value is in a form we can store                -> "unread": kept for a person, never out
       ("ten hours", a size with its unit in a column heading, another language)
     and never when our converter takes ANOTHER number out of the quote than the judge named, or
     the quote is cut out of a longer number ("40 cm" in "140 cm")
  4. the proof words are on that page, word for word, and share a word with our product's name
                                                      -> else "unproven": kept for a person, never out
     (the proof is a weak check; what releases a brand-page value is our own exact-product check
     of the page, carried as "exact", see enrichment/release.py)
A field the judge answers twice is "cannot tell".
A declined request or an answer that does not fit the shape is no judge answer: our own values
stay and go to a person (they are not blanked), and the call is tried again on the next run.

The judge releases nothing: what goes out with no person is decided by the release rule in code.
Port counts (fields of type "counts") are not judged here; they go to a person (D139).
Import this module only after the category is set, like steps.py.
"""

import re

from enrichment import matching as mt
from enrichment.category import CATEGORY
from enrichment.evidence import evidence_found
from enrichment.compare import same_value
from enrichment.extract import COUNT_FIELDS, TEXT_FIELDS, process_row
from enrichment.normalize import normalize, not_a_value, size3d_to_text

VERSION = "judge-v1"
ACCEPTED, UNPROVEN, REJECTED, CANNOT_TELL = "accepted", "unproven", "rejected", "cannot tell"
UNREAD = "unread"   # the quote is on the page, but our code could not re-read the value from it

SYSTEM = """You judge product data for a catalog team.

You get one product, the fields wanted, the values a first reader took from each web page, and the text of those pages. For each field, decide which value is true for THIS EXACT product: the same model, size, version and colour that the title names. Web pages often list several sizes or versions on one page, or are about a sibling product. A value that belongs to another size or version is wrong, even when it is on the brand's own page.

Rules:
- Use only the page texts given here. Never answer from memory. If the pages do not settle a field, the verdict is cannot_tell.
- For a value, give: the id of the page it is on (for example P3); "quote", the exact words from that page that state the value, copied word for word with the unit, kept short; "value", the value as written, with its unit; "proof", the exact words from the same page that show this value belongs to this exact product, copied word for word (for example the size or model name beside it, or the heading of its column or section). If the whole page is about this exact product only, the proof is the words on the page that say which product it is about.
- When pages disagree, prefer a page that is clearly about this exact product, and the brand's own page over a shop's. Say in "why", in one sentence, what made you believe it.
- The first reader's values are only candidates. They are often for the wrong size or version. Check them against the page text.
- cannot_tell is a good answer. A wrong value is worse than a blank.
- Answer every field once. For cannot_tell leave page, quote, value and proof empty and say in "why" what is missing."""


def fields():
    """The fields the judge is asked about: everything our reader fills as text (not counts)."""
    return list(TEXT_FIELDS)


def schema():
    item = {"type": "object",
            "properties": {"field": {"type": "string", "enum": fields()},
                           "verdict": {"type": "string", "enum": ["value", "cannot_tell"]},
                           "page": {"type": "string"}, "quote": {"type": "string"},
                           "value": {"type": "string"}, "proof": {"type": "string"},
                           "why": {"type": "string"}},
            "required": ["field", "verdict", "page", "quote", "value", "proof", "why"],
            "additionalProperties": False}
    return {"type": "object", "properties": {"fields": {"type": "array", "items": item}},
            "required": ["fields"], "additionalProperties": False}


def pages_for(read, host):
    """[(page, what our reader took from it)] -> the pages as the judge sees them, with ids P1, P2 ..."""
    return [{"id": f"P{i}", "url": page["url"], "site": host(page["url"]), "kind": page.get("kind", ""),
             "copy": bool(page.get("copy")), "exact": bool(page.get("exact")),
             "text": mt.spec_window(page["text"]), "read": page_out}
            for i, (page, page_out) in enumerate(read, 1)]


def build_request(row, out, pages):
    """(system, user) for one product. out: our finished row for it; pages: from pages_for()."""
    lines = ["PRODUCT", f"Title: {row['name']}", f"Brand: {row.get('brand') or '(not given)'}"]
    if row.get("model_number"):
        lines.append(f"Model number: {row['model_number']}")
    lines += ["", f"FIELDS WANTED (the product is {CATEGORY.product})"]
    lines += [f"- {f}: {CATEGORY.fields[f]['prompt']}" for f in fields()]
    lines += ["", "WHAT THE FIRST READER TOOK FROM EACH PAGE (candidates only)"]
    for p in pages:
        took = [f"{f} = {p['read'][f + '_value']} (quote: \"{p['read'].get(f + '_evidence', '')}\")"
                for f in fields() if p["read"].get(f + "_value")]
        lines.append(f"{p['id']} ({p['site']}): " + ("; ".join(took) if took else "nothing"))
    ours = [f"{f} = {out[f + '_value']}" for f in fields() if out.get(f + "_value")]
    lines += ["", "WHAT OUR RULE PICKED: " + ("; ".join(ours) if ours else "nothing"), "", "PAGES"]
    for p in pages:
        kind = "the brand's own site" if p["kind"] == "brand site" else "another site"
        note = ", a third party's saved copy, may be cut short or old" if p["copy"] else ""
        lines += [f"===== {p['id']}: {p['url']} ({kind}{note}) =====", p["text"], f"===== end of {p['id']} =====", ""]
    return SYSTEM, "\n".join(lines)


def _blank_answer():
    return {**{f: {"quote": "", "value": ""} for f in TEXT_FIELDS}, **{f: [] for f in COUNT_FIELDS}}


def _checked_value(row, field, page_text, quote, value):
    """The claim put through the reader's own checks (quote on the page, value from the quote,
    the field's rules). Returns (the value in our own words or "", the reason when it failed)."""
    page_row = {"product_id": row["product_id"], "brand": row.get("brand", ""),
                "model_number": row.get("model_number", ""), "page": page_text, "wanted": row["name"]}
    answer = {**_blank_answer(), field: {"quote": quote, "value": value}}
    got = process_row(page_row, lambda prompt: {"answer": answer},
                      {"run_id": "judge-check", "model": "check", "prompt_version": VERSION})
    return got.get(f"{field}_value") or "", got.get(f"{field}_reason") or got.get("error") or ""


def _plain(field, text):
    """What our converter alone makes of a piece of text, in our own words; "" when nothing."""
    if not (text or "").strip() or not_a_value(field, text):
        return ""
    try:
        value = normalize(field, text)
    except (ValueError, TypeError):
        return ""
    if value in (None, ""):
        return ""
    return size3d_to_text(value) if CATEGORY.type_of(field) == "size3d" else str(value)


_NUMBER = re.compile(r"\d+(?:[.,]\d+)?")
_WORDS = {w: n for n, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
    "sixteen seventeen eighteen nineteen twenty".split())}
_WORDS.update({"thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
               "hundred": 100})
_MEASURE_UNIT = re.compile(r"(mm|cm|inches|inch|in\b|\"|”|″)", re.I)


def _numbers(text):
    """The numbers a text states, as digits or as English number words ("ten hours" states 10)."""
    found = {float(n.replace(",", ".")) for n in _NUMBER.findall(text or "")}
    words = re.findall(r"[a-z]+", (text or "").lower())
    for i, w in enumerate(words):
        if w in _WORDS:
            found.add(float(_WORDS[w]))
            if _WORDS[w] >= 20 and i + 1 < len(words) and _WORDS.get(words[i + 1], 99) < 10:
                found.add(float(_WORDS[w] + _WORDS[words[i + 1]]))   # "twenty seven" (the hyphen is no letter)
    return found


def _has_unit(field, text):
    """Does a measure carry a unit our converter knows? Without one a size in mm is read as cm."""
    spec = CATEGORY.fields[field]
    if spec["type"] == "number":
        return any(re.search(unit["pattern"], text, re.I) for unit in spec["units"])
    if spec["type"] == "size3d":
        return bool(_MEASURE_UNIT.search(text))
    return True


def _unread_value(field, quote, value):
    """The judge's own value, kept for a person, when our code could not re-read it from the quote
    and nothing speaks against it. All of these must hold, else "":
      - the value alone converts to our form, and a measure carries a unit we know
      - our code reads no OTHER value from the quote
      - every number in the value is stated in the quote, as digits or as number words
      - the quote is more than a stray word
    """
    theirs, in_quote = _plain(field, value), _plain(field, quote)
    if not theirs or not _has_unit(field, value) or len((quote or "").strip()) < 4:
        return ""
    if in_quote and not same_value(field, in_quote, theirs):
        return ""
    if not _numbers(value) <= _numbers(quote):
        return ""
    return theirs


def _inside_a_number(quote, page_text):
    """True when the quote is found on the page only as part of a longer number: "40 cm" in "140 cm".
    Checked on plain text; a quote our looser finder matched some other way is left alone."""
    flat = lambda t: re.sub(r"\s+", " ", (t or "").lower())   # noqa: E731
    q, text = flat(quote).strip(), flat(page_text)
    if not q or not (q[0].isdigit() or q[-1].isdigit()):
        return False
    spots = [m.start() for m in re.finditer(re.escape(q), text)]
    if not spots:
        return False

    def clean(at):
        before, after = text[at - 1] if at else " ", text[at + len(q): at + len(q) + 2].ljust(2)
        head = not q[0].isdigit() or not (before.isdigit() or (before in ".," and at > 1 and text[at - 2].isdigit()))
        tail = not q[-1].isdigit() or not (after[0].isdigit() or (after[0] in ".," and after[1].isdigit()))
        return head and tail

    return not any(clean(at) for at in spots)


def _proof_is_about_us(proof, row):
    """The proof must be more than a stray word and share a word with our product's name."""
    words = lambda t: {w for w in re.findall(r"[a-z0-9]+", (t or "").lower()) if len(w) >= 3}   # noqa: E731
    ours = words(row.get("name", "")) | words(row.get("model_number", ""))
    return len((proof or "").strip()) >= 6 and bool(words(proof) & ours)


def check_claims(answer, row, pages):
    """{field: {"status", "value", "page", "url", "kind", "quote", "proof", "why", "reason"}} for every field.

    answer: the model's parsed answer, or None (declined, cut off, wrong shape).
    """
    by_id = {p["id"]: p for p in pages}
    given = [c for c in (answer or {}).get("fields", []) if isinstance(c, dict) and c.get("field") in fields()]
    claims = {c["field"]: c for c in given}
    twice = {c["field"] for c in given if sum(o["field"] == c["field"] for o in given) > 1}
    result = {}
    for field in fields():
        claim = claims.get(field)
        base = {"status": CANNOT_TELL, "value": "", "page": "", "url": "", "kind": "", "copy": False, "exact": False,
                "quote": "", "proof": "", "why": (claim or {}).get("why", ""), "reason": ""}
        if claim is None:
            result[field] = {**base, "reason": "no answer for this field"}
            continue
        if field in twice:   # two answers for one field: neither is believed
            result[field] = {**base, "reason": "the judge answered this field twice"}
            continue
        if claim.get("verdict") != "value":
            result[field] = base
            continue
        page = by_id.get((claim.get("page") or "").strip())
        base.update(page=claim.get("page", ""), quote=claim.get("quote", ""), proof=claim.get("proof", ""))
        if page is None:
            result[field] = {**base, "status": REJECTED, "reason": "names a page we do not hold"}
            continue
        base.update(url=page["url"], kind=page["kind"], copy=page["copy"], exact=bool(page.get("exact")))
        if not evidence_found(claim.get("quote", ""), page["text"]):
            result[field] = {**base, "status": REJECTED, "reason": "quote not on the page"}
            continue
        if _inside_a_number(claim["quote"], page["text"]):
            result[field] = {**base, "status": REJECTED, "reason": "the quote is cut out of a longer number on the page"}
            continue
        value, reason = _checked_value(row, field, page["text"], claim["quote"], claim.get("value", ""))
        if not value:
            reason = reason or "value does not follow from the quote"
            unread = _unread_value(field, claim["quote"], claim.get("value", ""))
            if unread:   # D139: a value with a checked quote goes to a person; it is never thrown away
                result[field] = {**base, "status": UNREAD, "value": unread, "reason": reason}
            else:
                result[field] = {**base, "status": REJECTED, "reason": reason}
            continue
        theirs = _plain(field, claim.get("value", ""))
        if theirs and not same_value(field, value, theirs):
            # our converter took another number out of the quote than the judge named (a width out of
            # "87 W x 37 D x 37 H" when the judge said the height): the judge's value is not confirmed
            result[field] = {**base, "status": REJECTED,
                             "reason": f"our reading of the quote ({value}) is not the judge's value ({theirs})"}
            continue
        base["value"] = value
        proof = claim.get("proof") or ""
        if not proof.strip() or not evidence_found(proof, page["text"]) or not _proof_is_about_us(proof, row):
            result[field] = {**base, "status": UNPROVEN, "reason": "proof of the exact product is not on the page"}
            continue
        result[field] = {**base, "status": ACCEPTED}
    return result


def judge(hosted, model, row, out, pages, effort="medium"):
    """One paid call for one product, then every claim checked. Returns (checked claims, the call's facts)."""
    system, user = build_request(row, out, pages)
    reply = hosted.ask(model, system, user, schema(), purpose=f"{VERSION} {row['product_id']}", effort=effort)
    return check_claims(reply["answer"], row, pages), reply
