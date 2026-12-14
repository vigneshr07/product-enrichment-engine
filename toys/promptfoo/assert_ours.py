"""Promptfoo custom check (D54): score one answer with OUR normalizer and compare.

Promptfoo calls get_assert(output, context) once per product and model. We read the
model's JSON answer, turn each value into our standard form (normalize), and compare it
with the answer key the way enrichment/score.py does. Our quote checks are NOT run here,
so this is the model's raw answer, before the pipeline's safety checks.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from enrichment.normalize import normalize  # noqa: E402
from enrichment.score import compare, load_answers  # noqa: E402

ANSWERS = load_answers("dev")


def get_assert(output, context):
    try:
        answer = json.loads(output)
    except json.JSONDecodeError:
        return {"pass": False, "score": 0, "reason": "not JSON"}
    expected = ANSWERS[context["vars"]["product_id"]]
    right, wrong, empty, notes = 0, 0, 0, []
    for field, exp in expected.items():
        if exp is None or field == "brand":   # brand is copied by code, not asked of the model
            continue
        if field == "ports":
            got = {}
            for entry in answer.get("ports") or []:
                if entry.get("count") is not None:
                    got[entry["type"]] = got.get(entry["type"], 0) + entry["count"]
            for kind, count in exp.items():
                if kind not in got:
                    empty += 1
                elif got[kind] == count:
                    right += 1
                else:
                    wrong += 1
                    notes.append(f"ports:{kind} {got[kind]} vs {count}")
            continue
        raw = ((answer.get(field) or {}).get("value") or "").strip()
        if not raw:
            empty += 1
            continue
        got = normalize(field, raw)
        if got is None:   # our normalizer can't read it: the pipeline rejects it, so not "wrong"
            empty += 1
            notes.append(f"{field} {raw!r} unreadable")
            continue
        outcome, _ = compare(field, got, exp)
        if outcome == "right":
            right += 1
        else:
            wrong += 1
            notes.append(f"{field} {raw!r} vs {exp}")
    filled = right + wrong
    return {
        "pass": wrong == 0,
        "score": right / filled if filled else 1.0,
        "reason": f"right {right}, wrong {wrong}, empty or unreadable {empty}" + (f"; {'; '.join(notes)}" if notes else ""),
    }
