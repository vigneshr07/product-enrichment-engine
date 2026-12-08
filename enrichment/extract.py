"""One product, start to finish (extraction spec sections 6 to 11).

process_row(row, ask, run_info) -> one output row (a dict).

`ask` is the model call. In real runs it is llm.ask; in tests it is a fake
that returns a canned answer, so this logic can be tested in seconds
without Ollama.
"""

import json
import re
from datetime import datetime, timezone

from enrichment.checks import (base_colors, dimensions_from_stand_row, find_source, fits_aspect_ratio, names_a_color, names_other_resolution, port_from_quote,
                               says_without_stand, value_from_quote)
from enrichment.llm import LLMError, LLMUnavailable
from enrichment.normalize import FIELDS, normalize, BACKLIGHT_WORDS, brand, brand_is_known, ports_to_text
from enrichment.prompt import TEXT_FIELDS, build_prompt

FIELD_COLUMNS = ["value", "raw", "status", "evidence", "source", "conflict", "confidence"]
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
    if field == "panel_type" and re.search(BACKLIGHT_WORDS, value, re.I) \
            and normalize("panel_type", value) is None:
        _set(out, field, status="not_found")   # LED/LCD are not panel types (spec v2)
        return []
    source = find_source(quote, row)
    if not quote.strip() or source is None:
        _set(out, field, status="rejected")
        return [f"{field}: quote not in text"]
    if field == "color" and not names_a_color(value):
        _set(out, field, status="rejected", source=source)
        return ["color: value is not a color"]
    if field == "color" and len(base_colors(quote)) > 1:
        # VR, 2026-12-06/07: the quote names several colors (versions on one page, or two-tone).
        # The text can't say which one this product is: fill nothing, send to review.
        _set(out, field, status="partial", source=source)
        return ["color: quote names several colors"]
    normalized = value_from_quote(field, value, quote)
    if normalized is None:
        _set(out, field, status="rejected", source=source)
        return [f"{field}: value not supported by quote"]
    if field == "dimensions":
        if not says_without_stand(quote):   # VR, 2026-12-06: unclear = blank and flagged
            _set(out, field, status="rejected", source=source)
            return ["dimensions: quote does not clearly say without stand"]
        if not dimensions_from_stand_row(value, quote):
            _set(out, field, status="rejected", source=source)
            return ["dimensions: value is not the without-stand row of the quote"]
        normalized = " x ".join(f"{n:.1f}" for n in normalized)
    if field == "resolution" and not fits_aspect_ratio(normalized, row.get(source)):
        _set(out, field, status="rejected", source=source)
        return ["resolution: does not fit the aspect ratio the text states"]
    if field == "panel_type" and normalized == "other":
        _set(out, field, status="not_found", raw=value, evidence=quote)   # VR, 2026-12-07: only IPS, VA, TN, OLED
        return ["panel_type: not one of IPS, VA, TN, OLED (left empty)"]
    _set(out, field, value=str(normalized), status="found", source=source)
    return []


def _ports(out, row, items):
    """Each stated port is checked on its own; field status sums them up."""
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
            reasons.append(f"ports {port_type}: quote not in text")
            continue
        if not port_from_quote(port_type, count, quote):
            rejected = True
            reasons.append(f"ports {port_type}: count or type not supported by quote")
            continue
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
    _set(out, "ports", value=ports_to_text(kept) if kept else "", status=status,
         evidence=" | ".join(quotes), source=source,
         raw="; ".join(f"{i.get('type')}:{i.get('count')}" for i in items or []
                       if i.get("quote", "").strip() or i.get("count") is not None))
    if partial:
        reasons.append("ports: type stated without count")
    if zeros:
        reasons.append(f"ports: {zeros} zero counts without quote ignored (note)")
    return reasons


# ---------- one product ----------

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
    if out["refresh_rate_value"] and names_other_resolution(out["refresh_rate_evidence"], out["resolution_value"]):
        # cross-field check (VR, 2026-12-08): the refresh rate belongs to another resolution, likely another model
        _set(out, "refresh_rate", value="", status="rejected")
        reasons.append("refresh_rate: quote names a different resolution")

    out["overall_status"] = "done"
    flagging = [r for r in reasons if "brand not on list" not in r and "(note)" not in r
                and not r.startswith("panel_type: not one of")]
    if flagging:
        # a rejected field alone no longer flags (VR, 2026-12-08): see confidence.review_by_level
        partial = any(out.get(f"{f}_status") in ("partial", "conflict") for f in FIELDS)
        out.update({"needs_review": "true" if partial else "false", "review_reason": "; ".join(flagging)})
    elif reasons:
        out["review_reason"] = "; ".join(reasons)   # noted, not flagged
    return out
