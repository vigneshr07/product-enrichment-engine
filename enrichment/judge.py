"""LLM-as-judge on disagreements (D55; design approved by VR 2026-12-14).

For every value where a pipeline model and the answer key (Icecat) disagree, a separate
local model (the judge) reads the sources and decides which value is right. Its calls are
then graded against VR's hand-check. The judge is a second opinion: our scorer stays the
source of truth (D54), and nothing in the pipeline is tuned from the judge's answers.

Design (VR, 2026-12-14):
  1. The judge sees: the field and its definition, the seller title and description,
     the saved manufacturer page if there is one, and two candidate values, A and B.
  2. Blind labels: it is not told which value is the model's and which is the answer key's;
     the order is shuffled (fixed per item, so a rerun gives the same order).
  3. It answers one of: A, B, same (one value written two ways), cant_tell; plus one
     sentence of reasoning, written BEFORE the verdict so the verdict follows from it.
  4. Judge model: Gemma 3 12B, temperature 0. It never judges its own values.
  5. Grading: the judge's verdict vs the verdict implied by VR's hand-check.

Input: data/runs/handcheck-judge.csv (built from the 4B and 8B runs) and its key file.

Usage:
  uv run python -m enrichment.judge run   [--limit N]   # writes data/runs/judge-gemma.csv
  uv run python -m enrichment.judge grade                # compares with VR's filled sheet
"""

import argparse
import csv
import random
import re
import time
from pathlib import Path

from enrichment import llm
from enrichment.category import CATEGORY
from enrichment.library import read_page
from enrichment.normalize import normalize
from enrichment.score import compare

JUDGE_MODEL = "gemma3:12b"        # D56: Gemma never judges its own values (none are in this set)
JUDGE_CONTEXT_TOKENS = 16384      # pages run to about 5,000 tokens; the extraction runs use 8,192
PAGE_CHARS = 40000                # VR: safe to change. Longer pages are cut, and the prompt says so.
SHEET = Path("data/runs/handcheck-judge.csv")
KEY = Path("data/runs/handcheck-judge-key.csv")
OUT = Path("data/runs/judge-gemma.csv")
INPUTS = {"dev": Path("data/golden/dev_input.csv"), "test": Path("data/golden/test_input.csv")}

VERDICTS = ["A", "B", "same", "cant_tell"]
SCHEMA = {
    "type": "object",
    "properties": {
        "reasoning": {"type": "string"},
        "verdict": {"type": "string", "enum": VERDICTS},
    },
    "required": ["reasoning", "verdict"],
}

# The judge applies the rules VR uses today. Ports follow D57 (inputs only, outputs are their
# own type), which is newer than the p4 prompt the models ran with.
PORTS_RULE = ("Count only ports of this exact type. Video ports (HDMI, DP) count inputs only: an output "
              "such as 'DisplayPort Out' is not a DP port. USB-C and USB-A count downstream ports only "
              "(sockets for devices); the upstream port that connects to the computer does not count.")
UNITS = {"screen_size": "inch", "refresh_rate": "Hz", "dimensions": "cm (width x height x depth)"}


def field_definition(field):
    """Plain-English definition of a scored field, e.g. 'ports:DP' or 'screen_size'."""
    if field.startswith("ports:"):
        return f"the number of {field.split(':', 1)[1]} ports on the monitor. {PORTS_RULE}"
    return CATEGORY.fields[field]["prompt"]


def show_value(field, value):
    """A value as the judge reads it: '(54.0, 32.7, 4.5)' -> '54.0 x 32.7 x 4.5 cm (width x height x depth)'."""
    text = str(value).strip()
    if not text or text == "None":
        return "(the model's answer could not be read as a value)"
    numbers = re.findall(r"\d+(?:\.\d+)?", text)
    if field == "dimensions" and len(numbers) == 3:
        text = " x ".join(numbers)
    unit = UNITS.get(field, "")
    return f"{text} {unit}".strip()


def blind_order(item_id, key_value, model_value):
    """(A, B, which_is_key): the two candidates in a shuffled order that is the same on every rerun."""
    if random.Random(item_id).random() < 0.5:
        return key_value, model_value, "A"
    return model_value, key_value, "B"


def build_items(sheet_rows, key_rows):
    """One item per (sheet row, distinct model value): the answer key's value vs that model value."""
    models_by_row = {}
    for k in key_rows:
        models_by_row.setdefault(k["row"], {}).setdefault(k["letter"], []).append(k["model"])
    items = []
    for row in sheet_rows:
        for letter in ("A", "B"):
            value = row.get(f"value_{letter}", "")
            if not value:
                continue
            item_id = f"{row['row']}{letter}"
            a, b, key_is = blind_order(item_id, row["answer_key"], value)
            items.append({
                "item": item_id, "row": row["row"], "split": row["split"], "product_id": row["product_id"],
                "field": row["field"], "answer_key": row["answer_key"], "model_value": value,
                "models": "+".join(sorted(models_by_row.get(row["row"], {}).get(letter, []))),
                "candidate_A": a, "candidate_B": b, "key_is": key_is,
            })
    return items


def judge_prompt(item, product, page_text):
    field = item["field"]
    if page_text is None:
        page_block = "(no manufacturer page was found for this product)"
    else:
        page_block = page_text[:PAGE_CHARS]
        if len(page_text) > PAGE_CHARS:
            page_block += "\n[... page cut here for length ...]"
    return f"""You are checking a product data value for {CATEGORY.product}.

Two sources gave different values for one field. Decide which value is right, using ONLY
the product text and manufacturer page below. Do not use outside knowledge.

Field: {field}
Definition: {field_definition(field)}

Candidate A: {show_value(field.split(':')[0], item['candidate_A'])}
Candidate B: {show_value(field.split(':')[0], item['candidate_B'])}

Seller title: {product['name']}
Seller description: {product['description'] or '(empty)'}

Manufacturer page:
{page_block}

Answer with:
- reasoning: one or two sentences, quoting the words in the sources that decide it.
- verdict: "A" if A is right, "B" if B is right, "same" if A and B are the same value
  written differently (for example rounding or a different order), "cant_tell" if the
  sources do not settle it.
"""


def run(limit=None):
    with open(SHEET) as f:
        sheet = list(csv.DictReader(f))
    with open(KEY) as f:
        key = list(csv.DictReader(f))
    items = build_items(sheet, key)[:limit]
    products = {}
    for split, path in INPUTS.items():
        with open(path) as f:
            products.update({r["product_id"]: r for r in csv.DictReader(f)})

    llm.CONTEXT_TOKENS = JUDGE_CONTEXT_TOKENS
    out = []
    for n, item in enumerate(items, 1):
        page = read_page(item["product_id"])
        prompt = judge_prompt(item, products[item["product_id"]], page[1] if page else None)
        started = time.monotonic()
        try:
            reply = llm.ask(prompt, model=JUDGE_MODEL, timeout=300, schema=SCHEMA)
            verdict, reasoning, error = reply["answer"]["verdict"], reply["answer"]["reasoning"], ""
        except llm.LLMUnavailable:
            raise
        except llm.LLMError as e:
            verdict, reasoning, error = "error", "", str(e)
        seconds = round(time.monotonic() - started, 1)
        out.append({**item, "judge_verdict": verdict, "judge_says": judge_meaning(verdict, item["key_is"]),
                    "reasoning": reasoning, "error": error, "seconds": seconds})
        print(f"  {n} of {len(items)}: row {item['row']} {item['field']} -> {verdict} "
              f"({judge_meaning(verdict, item['key_is'])}, {seconds} s)")
    with open(OUT, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(out[0]))
        writer.writeheader()
        writer.writerows(out)
    print(f"written to {OUT}")


def judge_meaning(verdict, key_is):
    """Translate A/B back: 'key right', 'model right', 'same', 'cant_tell' or 'error'."""
    if verdict in ("A", "B"):
        return "key right" if verdict == key_is else "model right"
    return verdict


def vr_meaning(row, model_value, field):
    """What VR's hand-check says about the key value vs this model value.

    VR fills true_value (as written on the page, e.g. "75Hz", "806.1 x 114.7 x 356.5 mm")
    and answer_key_ok (yes / no / unclear, or blank). The true value is read with the
    project's own normalizer and compared the way the scorer compares, so units and
    spacing don't matter. Fixed 2026-12-14: the first version compared raw text and
    ignored the key when answer_key_ok was blank.
    """
    ok = row["answer_key_ok (yes/no/unclear)"].strip().lower()
    true_text = row["true_value"].strip()
    if ok == "unclear" or true_text.lower() == "unclear":
        return "cant_tell"
    if ok == "yes":
        return "key right"
    truth = _true_value(field, true_text)
    if truth is None:
        return "cant_tell" if not true_text else "neither"
    if _same(field, truth, _sheet_value(field, row["answer_key"])):
        return "key right"
    if _same(field, truth, _sheet_value(field, model_value)):
        return "model right"
    return "neither"


def _numbers(text):
    return [float(n) for n in re.findall(r"\d+(?:\.\d+)?", str(text))]


def _sheet_value(field, text):
    """A key or model value as the sheet stores it ('24.0', '1920x1080', '(54.0, 32.7, 4.5)', '2')."""
    base = field.split(":")[0]
    kind = CATEGORY.type_of(base)
    nums = _numbers(text)
    if kind == "counts":
        return int(nums[0]) if nums else None
    if kind == "number":
        return nums[0] if nums else None
    if kind == "size3d":
        return tuple(nums) if len(nums) == 3 else None
    return normalize(base, str(text)) if str(text).strip() not in ("", "None") else None


def _true_value(field, text):
    """VR's true value, read by our normalizer; a bare number is taken as is (e.g. '75')."""
    if not text:
        return None
    base = field.split(":")[0]
    kind = CATEGORY.type_of(base)
    if kind == "counts":
        nums = _numbers(text)
        return int(nums[0]) if nums else None
    value = normalize(base, text)
    if value is None and kind == "number":
        nums = _numbers(text)
        value = nums[0] if nums else None
    return value


def _same(field, a, b):
    if a is None or b is None:
        return False
    if CATEGORY.type_of(field.split(":")[0]) == "number":
        a, b = float(a), float(b)
    return compare(field, a, b)[0] == "right"


def _is_checked(row):
    """VR filled the row: a true value or an answer-key verdict. Empty rows are skipped, not 'cant_tell'."""
    return bool(row["true_value"].strip() or row["answer_key_ok (yes/no/unclear)"].strip())


def grade():
    with open(SHEET) as f:
        lines = f.read().splitlines()
    while lines and not lines[0].startswith("row,"):   # Numbers' CSV export can add a title line first
        lines.pop(0)
    sheet = {r["row"]: r for r in csv.DictReader(lines)}
    with open(OUT) as f:
        judged = list(csv.DictReader(f))
    agree, total, rows = 0, 0, []
    unchecked = [j["item"] for j in judged if not _is_checked(sheet[j["row"]])]
    if unchecked:
        print(f"Not graded (VR has not filled the row yet): {', '.join(unchecked)}\n")
    for j in judged:
        if j["item"] in unchecked:
            continue
        vr = vr_meaning(sheet[j["row"]], j["model_value"], j["field"])
        match = j["judge_says"] == vr
        agree += match
        total += 1
        rows.append((j["item"], j["field"], j["answer_key"], j["model_value"], vr, j["judge_says"], match))
    print(f"{'item':5} {'field':13} {'key':>12} {'model':>12} {'VR says':>12} {'judge says':>12}")
    for item, field, key, model, vr, judge, match in rows:
        print(f"{item:5} {field:13} {key[:12]:>12} {model[:12]:>12} {vr:>12} {judge:>12} {'' if match else '  <- differs'}")
    print(f"\nJudge agrees with VR on {agree} of {total} ({100 * agree / total:.0f}%)")


def main():
    parser = argparse.ArgumentParser(description="LLM-as-judge on disagreements (D55).")
    parser.add_argument("action", choices=["run", "grade"])
    parser.add_argument("--limit", type=int, help="only the first N items (smoke test)")
    args = parser.parse_args()
    if args.action == "run":
        run(args.limit)
    else:
        grade()


if __name__ == "__main__":
    main()
