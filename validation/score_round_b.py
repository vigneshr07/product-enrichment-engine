"""Phase 5 (D87, D90), throwaway: score Round B's 30 products against VR's answer key.

Answer key: validation/labels/answer_key_30.csv (from VR's answer_key_30_filled.xlsx, 2026-12-16).
Outputs: data/validation/round_b_<tag>_<category>.csv for tag short and long.

Rules, set before scoring:
- choice fields: right only if equal to the key.
- numbers: right if within 1% of the key or half a unit, near miss if within 5% (the key's numbers
  are often inch conversions from another shop's page), else wrong.
- key "unknown" and the tool filled it: "unverifiable" (no source says it), counted apart.
- a blank where the key has a value is split by whether the chosen page states it (a rough text
  search for the value or its words): "page had it" (the tool missed it) or "page lacked it".

Run:  uv run python validation/score_round_b.py
"""

import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "validation"
KEY = ROOT / "validation" / "labels" / "answer_key_30.csv"
CATS = {"H": "headphones", "T": "tshirts", "B": "bookcases"}
NUMBER = {"battery_life", "weight", "fabric_weight", "width", "height", "depth", "shelves"}

# words that show a choice value is stated on a page (rough)
WORDS = {
    "over-ear": r"over[- ]?(the[- ])?ear|around[- ]?(the[- ])?ear|circumaural", "on-ear": r"on[- ]?ear|supra[- ]?aural",
    "wireless": r"wireless|bluetooth", "wired": r"wired|cable|3\.5 ?mm",
    "cotton": r"cotton", "regular": r"regular fit|classic fit|standard fit|retail fit", "relaxed": r"relaxed|loose fit",
    "short": r"short[- ]sleeve", "crew": r"crew[- ]?neck|crew", "particleboard": r"particle ?board|chipboard",
    "engineered wood": r"engineered wood", "solid wood": r"solid (wood|pine)", "metal": r"steel|metal",
    "yes": r"noise[- ]cancel", "no": r"(?!x)x",  # a page rarely says "no noise cancelling": counted as lacked
}
NUMBER_UNITS = {  # how a key number in our unit could appear on a page
    "battery_life": [1], "weight": [1, 1 / 28.3495], "fabric_weight": [1, 1 / 33.906],
    "width": [1, 1 / 2.54, 10], "height": [1, 1 / 2.54, 10], "depth": [1, 1 / 2.54, 10], "shelves": [1],
}


def load_key():
    key = defaultdict(dict)
    for r in csv.DictReader(KEY.open()):
        key[r["product_id"]][r["field"]] = r["value"].strip()
    return key


def chosen_files():
    pages = {r["url"]: r["file"] for r in csv.DictReader((DATA / "round_b_pages.csv").open()) if r["file"]}
    return {(r["tag"], r["product_id"]): pages.get(r["chosen"]) for r in csv.DictReader((DATA / "round_b_log.csv").open())
            if r["chosen"]}


def page_text(name, cache={}):
    if not name:
        return ""
    if name not in cache:
        path = DATA / "pages" / name
        if name.endswith(".pdf"):
            from pypdf import PdfReader
            text = " ".join(p.extract_text() or "" for p in PdfReader(str(path)).pages)
        else:
            raw = path.read_text(errors="ignore")
            raw = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
            text = re.sub(r"<[^>]+>", " ", raw)
        cache[name] = re.sub(r"\s+", " ", text)
    return cache[name]


def page_states(field, expected, text):
    if not text:
        return False
    if field in NUMBER:
        target = float(expected)
        for factor in NUMBER_UNITS[field]:
            want = target * factor
            for m in re.finditer(r"\d+(?:\.\d+)?", text):
                if abs(float(m.group()) - want) <= max(0.5, 0.03 * want):
                    return True
        return False
    return bool(re.search(WORDS.get(expected, re.escape(expected)), text, re.I))


def grade(field, got, expected):
    if expected.lower() == "unknown":
        return "unverifiable"
    if field in NUMBER:
        try:
            g, e = float(got), float(expected)
        except ValueError:
            return "wrong"
        diff = abs(g - e)
        if diff <= max(0.5, 0.01 * e):
            return "right"
        return "near miss" if diff <= 0.05 * e else "wrong"
    return "right" if got.strip().lower() == expected.lower() else "wrong"


def main():
    key, files = load_key(), chosen_files()
    details = []
    for tag in ("short", "long"):
        for prefix, cat in CATS.items():
            for row in csv.DictReader((DATA / f"round_b_{tag}_{cat}.csv").open()):
                pid = row["product_id"]
                for field, expected in key[pid].items():
                    got = row.get(f"{field}_value", "").strip()
                    conf = row.get(f"{field}_confidence", "")
                    if got:
                        outcome = grade(field, got, expected)
                    elif expected.lower() == "unknown":
                        outcome = "blank, right to"
                    else:
                        had = page_states(field, expected, page_text(files.get((tag, pid))))
                        outcome = "blank, page had it" if had else "blank, page lacked it"
                    details.append(dict(tag=tag, cat=cat, pid=pid, field=field, got=got, expected=expected,
                                        conf=conf, outcome=outcome, review=row["needs_review"]))
    out = DATA / "round_b_value_grades.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(details[0]), lineterminator="\n")
        w.writeheader(); w.writerows(details)

    order = ["right", "near miss", "wrong", "unverifiable", "blank, page had it", "blank, page lacked it",
             "blank, right to"]
    for tag in ("short", "long"):
        print(f"\n===== {tag} titles =====")
        print(f"{'':<12}" + "".join(f"{o:>15}" for o in order) + f"{'accuracy':>10}{'coverage':>10}")
        for cat in list(CATS.values()) + ["all"]:
            c = Counter(d["outcome"] for d in details if d["tag"] == tag and cat in (d["cat"], "all"))
            filled = c["right"] + c["near miss"] + c["wrong"]
            knowable = filled + c["blank, page had it"] + c["blank, page lacked it"]
            acc = c["right"] / filled if filled else 0
            cov = c["right"] / knowable if knowable else 0
            print(f"{cat:<12}" + "".join(f"{c[o]:>15}" for o in order) + f"{acc:>10.0%}{cov:>10.0%}")
        print("\nby field (right / near / wrong / blank-had / blank-lacked):")
        for field in sorted({d["field"] for d in details}):
            c = Counter(d["outcome"] for d in details if d["tag"] == tag and d["field"] == field)
            print(f"  {field:<17}{c['right']:>3}{c['near miss']:>3}{c['wrong']:>3}{c['blank, page had it']:>4}"
                  f"{c['blank, page lacked it']:>4}")
        print("\nby confidence (right / near / wrong / unverifiable):")
        for conf in ("high", "medium", "low"):
            c = Counter(d["outcome"] for d in details if d["tag"] == tag and d["conf"] == conf)
            print(f"  {conf:<8}{c['right']:>4}{c['near miss']:>4}{c['wrong']:>4}{c['unverifiable']:>4}")
        print("\nwrong, near miss and unverifiable values:")
        for d in details:
            if d["tag"] == tag and d["outcome"] in ("wrong", "near miss", "unverifiable"):
                seen = "review" if d["review"] == "true" else "OUT UNSEEN"
                print(f"  {d['pid']:<4}{d['field']:<15} got {d['got']:<16} key {d['expected']:<16}"
                      f"{d['outcome']:<13}{d['conf']:<7}{seen}")
    print(f"\nper value: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
