"""One product, start to finish (extraction spec sections 6 to 11).

process_row(row, ask, run_info) -> one output row (a dict).

`ask` is the model call. In real runs it is llm.ask; in tests it is a fake
that returns a canned answer, so this logic can be tested in seconds
without Ollama.
"""

import json
import re
from datetime import datetime, timezone

from enrichment.checks import find_source, port_from_quote, value_from_quote
from enrichment.decode import decode_screen_size
from enrichment.llm import LLMError
from enrichment.normalize import FIELDS, normalize, BACKLIGHT_WORDS, brand, brand_is_known, ports_to_text
from enrichment.prompt import TEXT_FIELDS, build_prompt

FIELD_COLUMNS = ["value", "raw", "status", "evidence", "source", "conflict", "model_confidence"]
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
    if field == "panel_type" and re.search(BACKLIGHT_WORDS, value, re.I) \
            and normalize("panel_type", value) is None:
        _set(out, field, status="not_found")   # LED/LCD are not panel types (spec v2)
        return []
    source = find_source(quote, row)
    if not quote.strip() or source is None:
        _set(out, field, status="rejected")
        return [f"{field}: quote not in text"]
    normalized = value_from_quote(field, value, quote)
    if normalized is None:
        _set(out, field, status="rejected", source=source)
        return [f"{field}: value not supported by quote"]
    if field == "dimensions":
        normalized = " x ".join(f"{n:.1f}" for n in normalized)
    _set(out, field, value=str(normalized), status="found", source=source)
    return []


def _ports(out, row, items):
    """Each stated port is checked on its own; field status sums them up."""
    kept, quotes, reasons, partial, rejected = {}, [], [], False, False
    for item in items or []:
        quote, port_type, count = item.get("quote", ""), item.get("type"), item.get("count")
        if not quote.strip() and count is None:
            continue   # model listed a type with nothing stated: same as not mentioned
        if not quote.strip() or find_source(quote, row) is None:
            rejected = True
            reasons.append(f"ports {port_type}: quote not in text")
            continue
        if not port_from_quote(port_type, count, quote):
            rejected = True
            reasons.append(f"ports {port_type}: count or type not supported by quote")
            continue
        quotes.append(quote)
        if count is None:
            partial = True   # type stated, count not
        else:
            kept[port_type] = count
    status = ("rejected" if rejected else "partial" if partial
              else "found" if kept else "not_found")
    _set(out, "ports", value=ports_to_text(kept) if kept else "", status=status,
         evidence=" | ".join(quotes),
         raw="; ".join(f"{i.get('type')}:{i.get('count')}" for i in items or []
                       if i.get("quote", "").strip() or i.get("count") is not None))
    if partial:
        reasons.append("ports: type stated without count")
    return reasons


def _decode(out, row):
    """Dell screen size from the model code. Text wins if both exist."""
    decoded, code = decode_screen_size(row)
    if decoded is None:
        return []
    if out["screen_size_status"] == "found":
        if float(out["screen_size_value"]) != decoded:
            _set(out, "screen_size", status="conflict",
                 conflict=f"{decoded} (decoded from {code})")
            return [f"screen_size: text vs decoded {code}"]
        return []
    if out["screen_size_status"] == "not_found":
        _set(out, "screen_size", value=str(decoded), raw=code, status="found",
             evidence=code, source="decoded")
        return ["screen_size decoded"]
    return []


# ---------- one product ----------

def process_row(row, ask, run_info):
    out = empty_row(row, run_info)
    try:
        result = ask(build_prompt(row))
    except LLMError as error:
        out.update({"overall_status": "error", "error": str(error),
                    "needs_review": "true", "review_reason": "error"})
        return out

    answer = result["answer"]
    out.update({"seconds": result.get("seconds", ""),
                "prompt_tokens": result.get("prompt_tokens") or "",
                "answer_tokens": result.get("answer_tokens") or "",
                "model_answer": json.dumps(answer, ensure_ascii=False)})
    if not isinstance(answer, dict) or any(f not in answer for f in TEXT_FIELDS + ["ports"]):
        out.update({"overall_status": "error", "error": "answer not in the expected shape",
                    "needs_review": "true", "review_reason": "error"})
        return out

    reasons = _brand(out, row)
    for field in TEXT_FIELDS:
        reasons += _text_field(out, row, field, answer.get(field))
    reasons += _ports(out, row, answer.get("ports"))
    reasons += _decode(out, row)

    out["overall_status"] = "done"
    flagging = [r for r in reasons if "brand not on list" not in r]
    if flagging:
        out.update({"needs_review": "true", "review_reason": "; ".join(flagging)})
    elif reasons:
        out["review_reason"] = "; ".join(reasons)   # noted, not flagged
    return out
