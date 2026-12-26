"""One product, start to finish (docs/phase1-extraction-design.md, sections 6 to 11).

process_row(row, ask, run_info) -> one output row (a dict).

`ask` is the model call. In real runs it is llm.ask; in tests it is a fake
that returns a canned answer, so this logic can be tested in seconds
without Ollama.
"""

import json
from datetime import datetime, timezone

from enrichment import fixes

from enrichment.category import CATEGORY
from enrichment.checks import find_source, value_from_quote
from enrichment.evidence import extended_quote
from enrichment.llm import LLMError, LLMUnavailable
from enrichment.normalize import normalize
from enrichment.normalize import FIELDS, brand, brand_is_known, counts_to_text, not_a_value, size3d_to_text
from enrichment.prompt import COUNT_FIELDS, TEXT_FIELDS, build_prompt

RULES = CATEGORY.rules   # the category's own checks (enrichment/categories/<name>/rules.py)

FIELD_COLUMNS = ["value", "raw", "status", "evidence", "source", "conflict", "confidence", "reason"]
# reason: why a check removed or doubted the value (D78); travels with the value through the page merge
# confidence: high / medium / low from enrichment/confidence.py (Phase 3); was "model_confidence", never filled
# model_answer keeps the model's full raw answer, so checks can be fixed and
# re-applied later without asking the model again.
EXTRA_COLUMNS = ["review_reason", "seconds", "prompt_tokens", "answer_tokens", "model_answer"]


def output_columns():
    cols = ["product_id", "detected_model_number", "overall_status", "needs_review", "error"]
    for field in FIELDS:
        cols += [f"{field}_{c}" for c in FIELD_COLUMNS]
    return cols + EXTRA_COLUMNS + ["run_id", "model", "prompt_version", "timestamp"]


def empty_row(row, run_info):
    out = {c: "" for c in output_columns()}
    out.update({
        "product_id": row.get("product_id", ""),
        "detected_model_number": (row.get("model_number") or "").strip(),
        "needs_review": "false",
        "run_id": run_info["run_id"], "model": run_info["model"],
        "prompt_version": run_info["prompt_version"],
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    })
    return out


def skipped_row(row, run_info, reason):
    out = empty_row(row, run_info)
    out.update({"overall_status": "skipped", "error": reason})
    return out


# ---------- per field ----------

def _set(out, field, **values):
    for key, value in values.items():
        out[f"{field}_{key}"] = value


def _brand(out, row):
    raw = (row.get("brand") or "").strip()
    if not raw:
        _set(out, "brand", status="not_found")
        return []
    _set(out, "brand", value=brand(raw), raw=raw, status="found", evidence=raw, source="brand")
    return [] if brand_is_known(raw) else ["brand not on list"]


def _text_field(out, row, field, item):
    quote, value = (item or {}).get("quote", ""), (item or {}).get("value", "")
    if not quote.strip() and not value.strip():
        _set(out, field, status="not_found")
        return []
    _set(out, field, raw=value, evidence=quote)
    if not_a_value(field, value):
        _set(out, field, status="not_found")   # e.g. LED/LCD are not panel types (spec v2)
        return []
    source = find_source(quote, row)
    if not quote.strip() or source is None:
        _set(out, field, status="rejected")
        return [f"{field}: quote not in text"]
    stop = RULES.quote_check(field, value, quote)
    if stop:
        _set(out, field, status=stop[0], source=source)
        return [stop[1]]
    from enrichment.normalize import USED
    USED.clear()
    normalized = value_from_quote(field, value, quote)
    if normalized is None:
        # 4b (VR, 2026-12-15): a quote cut off just before its unit may run on in the source
        longer = extended_quote(quote, row.get(source))
        if longer != quote and value_from_quote(field, value, longer) is not None:
            quote = longer
            normalized = value_from_quote(field, value, quote)
            _set(out, field, evidence=quote)
    if normalized is None and hasattr(RULES, "unitless_value"):
        normalized = RULES.unitless_value(field, value, quote, row.get(source))   # e.g. "Diagonal 21.5"
    if normalized is None:
        _set(out, field, status="rejected", source=source)
        return [f"{field}: value not supported by quote"]
    if fixes.on("largest_quote") and CATEGORY.fields[field].get("pick") == "largest":
        # D92 finding 11: the model answered "30 hours"; its quote says "30 h ANC on, 40 h off"
        in_quote = normalize(field, quote)
        if in_quote is not None and in_quote > normalized:
            normalized = in_quote
    stop = RULES.value_check(field, value, quote, normalized, row.get(source))
    if stop:
        # not_found: the category leaves it empty on purpose (no source); otherwise flagged
        _set(out, field, status=stop[0], **({} if stop[0] == "not_found" else {"source": source}))
        return [stop[1]]
    if CATEGORY.type_of(field) == "size3d":
        normalized = size3d_to_text(normalized)
    _set(out, field, value=str(normalized), status="found", source=source)
    # D92: read by a new rule, not a plain number-and-unit match: confidence makes it medium at most
    notes = [f"{field}: read by {', '.join(sorted(USED))} (note)"] if USED else []
    doubt = RULES.page_doubt(field, normalized, row.get(source)) if hasattr(RULES, "page_doubt") else None
    if doubt:   # the value stays; confidence.level makes it "low" (D45 option 2, 2026-12-15)
        _set(out, field, conflict=doubt)
        return [f"{field}: {doubt}"] + notes
    return notes


def _counts(out, row, field, items):
    """Each stated kind (port type) is checked on its own; field status sums them up."""
    kept, quotes, reasons, partial, rejected = {}, [], [], False, False
    zeros, sources = 0, set()
    for item in items or []:
        quote, port_type, count = item.get("quote", ""), item.get("type"), item.get("count")
        if not quote.strip() and count in (None, 0):
            # model listed a type with nothing stated, or "0" with no quote: same as not mentioned,
            # never stored as 0. The 4B model fills the whole type list with 0s (p4's longer list,
            # 2026-12-07). Noted, not flagged: many zeros can also mean a cut-off prompt (2026-12-01).
            zeros += count == 0
            continue
        if not quote.strip() or find_source(quote, row) is None:
            rejected = True
            reasons.append(f"{field} {port_type}: quote not in text")
            continue
        if hasattr(RULES, "port_kind"):   # D121: the quote decides the type, unless the model listed that one too
            kind = RULES.port_kind(port_type, quote)
            if kind != port_type and not any(i.get("type") == kind and i.get("quote", "").strip() for i in items) \
                    and RULES.count_supported(field, kind, count, quote):
                reasons.append(f"{field} {port_type}: the quote says {kind}: read by its quote (note)")
                port_type = kind
        if not RULES.count_supported(field, port_type, count, quote):
            rejected = True
            reasons.append(f"{field} {port_type}: count or type not supported by quote")
            continue
        if hasattr(RULES, "named_once") and count in (None, 1) and RULES.named_once(port_type, quote):
            count = 1
            reasons.append(f"{field} {port_type}: no number, read by its name (note)")   # D122: medium at most
        quotes.append(quote)
        sources.add(find_source(quote, row))
        if count is None:
            partial = True   # type stated, count not
        else:
            # Two entries of one type are added up (VR, 2026-12-07): Lenovo T24v-30 lists
            # "1x USB 2.0" and "3x USB 3.2 ... downstream" = USB-A 4. Before, the last one won.
            kept[port_type] = kept.get(port_type, 0) + count
    status = ("rejected" if rejected else "partial" if partial
              else "found" if kept else "not_found")
    source = "page" if "page" in sources else next(iter(sorted(sources - {None})), "")
    _set(out, field, value=counts_to_text(field, kept) if kept else "", status=status,
         evidence=" | ".join(quotes), source=source,
         raw="; ".join(f"{i.get('type')}:{i.get('count')}" for i in items or []
                       if i.get("quote", "").strip() or i.get("count") is not None))
    if partial:
        reasons.append(f"{field}: type stated without count")
    if zeros:
        reasons.append(f"{field}: {zeros} zero counts without quote ignored (note)")
    return reasons


# ---------- one product ----------

def _plain_quotes(answer):
    """6b: the reader sometimes writes an inch mark as \\" inside its answer ('31.38\\"W'). The extra
    backslash is not on the page, so the quote was "not in text" and three right sizes were thrown
    away (Bush Cabot bookcase, once the reader was shown the title)."""
    if isinstance(answer, str):
        return answer.replace('\\"', '"')
    if isinstance(answer, list):
        return [_plain_quotes(a) for a in answer]
    if isinstance(answer, dict):
        return {k: _plain_quotes(v) for k, v in answer.items()}
    return answer


def process_row(row, ask, run_info):
    out = empty_row(row, run_info)
    try:
        result = ask(build_prompt(row))
    except LLMUnavailable:
        raise   # Ollama is down: the runner stops the run, no error row
    except LLMError as error:
        out.update({"overall_status": "error", "error": str(error),
                    "needs_review": "true", "review_reason": "error"})
        return out

    answer = result["answer"]
    if fixes.on("plain_quotes"):
        answer = _plain_quotes(answer)
    out.update({"seconds": result.get("seconds", ""),
                "prompt_tokens": result.get("prompt_tokens") or "",
                "answer_tokens": result.get("answer_tokens") or "",
                "model_answer": json.dumps(answer, ensure_ascii=False)})
    if not isinstance(answer, dict) or any(f not in answer for f in TEXT_FIELDS + COUNT_FIELDS):
        out.update({"overall_status": "error", "error": "answer not in the expected shape",
                    "needs_review": "true", "review_reason": "error"})
        return out

    reasons = _brand(out, row)
    for field in TEXT_FIELDS:
        found = _text_field(out, row, field, answer.get(field))
        _set(out, field, reason="; ".join(found))
        reasons += found
    for field in COUNT_FIELDS:
        found = _counts(out, row, field, answer.get(field))
        _set(out, field, reason="; ".join(found))
        reasons += found
    for field, reason in RULES.cross_checks(out):   # checks across fields, e.g. refresh rate vs resolution
        _set(out, field, value="", status="rejected",
             reason="; ".join(filter(None, [out[f"{field}_reason"], reason])))
        reasons.append(reason)

    out["overall_status"] = "done"
    flagging = [r for r in reasons if "brand not on list" not in r and "(note)" not in r
                and not r.startswith(RULES.NOTES)]
    if flagging:
        # a rejected field alone no longer flags (VR, 2026-12-08): see confidence.review_by_level
        partial = any(out.get(f"{f}_status") in ("partial", "conflict") for f in FIELDS)
        out.update({"needs_review": "true" if partial else "false", "review_reason": "; ".join(flagging)})
    elif reasons:
        out["review_reason"] = "; ".join(reasons)   # noted, not flagged
    return out
