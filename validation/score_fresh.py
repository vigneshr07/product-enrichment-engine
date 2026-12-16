"""Phase 5 (D92 rerun), throwaway: score the 45 fresh products against VR's key (D95).

Key: validation/labels/answer_key_75.csv (fresh ids N...). Runs: data/validation/round_b_<tag>_<category>.csv.
Rules (VR approved 2026-12-16, the old 30's rules applied to the new fields and fresh monitors):
- numbers: right within 0.5 or 1% of the key, whichever is larger; within 5% is a near miss,
  counted as wrong. (Looser on screen size than the Phase 4 scorer the 10 test monitors use,
  which needs the same value to one decimal: 32 vs 31.6 is right here, wrong there.)
- choices and resolution: right only if equal to the key.
- monitor dimensions: right if each of W, H, D is within 1 cm.
- ports: each connector type in the key is one value, as in Phase 4: right if the count is
  equal; a type the tool left out is not filled; a type only the tool names is ignored.
- key "unknown": not counted in accuracy or coverage ("unverifiable" if the tool filled it).
Accuracy = right / (right + wrong); coverage = right / values the key knows.
Per value grades go to data/validation/fresh_grades_<tag>.csv.

Run:  uv run python validation/score_fresh.py fresh freshb
"""
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "validation"
KEY = ROOT / "validation" / "labels" / "answer_key_75.csv"
CATS = ["monitors", "headphones", "bookcases", "apparel", "furniture"]
NUMBER = {"screen_size", "refresh_rate", "battery_life", "weight", "width", "height", "depth", "shelves",
          "material_percent"}


def load_key():
    key = defaultdict(dict)
    for r in csv.DictReader(KEY.open()):
        if r["product_id"].startswith("N"):
            key[r["product_id"]][r["field"]] = r["value"].strip()
    return key


def ports(text):
    out = {}
    for part in text.split(";"):
        if ":" in part:
            kind, n = part.rsplit(":", 1)
            try:
                out[kind.strip()] = int(float(n))
            except ValueError:
                pass
    return out


def grade(field, got, expected):
    """right, near miss, or wrong, for a filled value the key knows."""
    if field in NUMBER:
        try:
            g, e = float(got), float(expected)
        except ValueError:
            return "wrong"
        diff = abs(g - e)
        if diff <= max(0.5, 0.01 * e):
            return "right"
        return "near miss" if diff <= 0.05 * e else "wrong"
    if field == "dimensions":
        g = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", got)]
        e = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", expected)]
        return "right" if len(g) == 3 and all(abs(a - b) <= 1.0 for a, b in zip(g, e)) else "wrong"
    return "right" if got.strip().lower() == expected.strip().lower() else "wrong"


def score(tag, cat, key):
    path = DATA / f"round_b_{tag}_{cat}.csv"
    if not path.exists():
        return None, []
    rows = [r for r in csv.DictReader(path.open()) if r["product_id"] in key]
    c, details = Counter(), []
    for row in rows:
        pid = row["product_id"]
        review = row["needs_review"] == "true"
        c["review" if review else "publish"] += 1
        for field, expected in key[pid].items():
            got, status = row.get(f"{field}_value", "").strip(), row.get(f"{field}_status", "")
            conf = row.get(f"{field}_confidence") or ""
            c["slots"] += 1
            c["filled"] += bool(got)
            c["rejected"] += status == "rejected"
            if got:
                c[conf or "none"] += 1
            units = ([(f"ports:{k}", str(n), str(ports(got).get(k, "")) if got else "")
                      for k, n in ports(expected).items() if n]
                     if field == "ports" and expected != "unknown" else [(field, expected, got)])
            for unit, exp, g in units:
                if exp.lower() == "unknown":
                    outcome = "unverifiable" if g else "unknown"
                elif not g:
                    outcome = "rejected" if status == "rejected" else "not filled"
                else:
                    outcome = grade(field, g, exp)
                if exp.lower() != "unknown":
                    c["knowable"] += 1
                if outcome in ("right", "wrong", "near miss"):
                    c["right" if outcome == "right" else "bad"] += 1
                    c["near"] += outcome == "near miss"
                    c["unseen"] += outcome != "right" and not review
                c["unverifiable"] += outcome == "unverifiable"
                details.append({"tag": tag, "category": cat, "product_id": pid, "field": unit, "expected": exp,
                                "got": g, "outcome": outcome, "status": status, "confidence": conf,
                                "needs_review": row["needs_review"], "source": row.get(f"{field}_source", ""),
                                "evidence": (row.get(f"{field}_evidence") or "")[:200]})
    return c, details


def line(name, c):
    graded = c["right"] + c["bad"]
    acc = c["right"] / graded if graded else 0
    cov = c["right"] / c["knowable"] if c["knowable"] else 0
    return (f"{name:<11}{acc:>6.0%} ({c['right']}/{graded}){'':<1}{cov:>6.0%} ({c['right']}/{c['knowable']})"
            f"{c['filled']:>5}/{c['slots']:<4}{c['rejected']:>5}{c['high']:>6}{c['medium']:>5}{c['low']:>5}"
            f"{c['review']:>7}{c['publish']:>8}{c['unseen']:>8}{c['near']:>6}")


def main():
    key = load_key()
    for tag in sys.argv[1:]:
        print(f"\n===== {tag} (fresh 45, VR's key) =====")
        print(f"{'':<11}{'accuracy':>16}{'coverage':>15}{'filled':>10}{'rej':>5}{'high':>6}{'med':>5}{'low':>5}"
              f"{'review':>7}{'publish':>8}{'unseen':>8}{'near':>6}")
        total, everything = Counter(), []
        for cat in CATS:
            c, details = score(tag, cat, key)
            if c is None:
                print(f"{cat:<11}(no run file)")
                continue
            print(line(cat, c))
            total.update(c)
            everything += details
        print(line("all", total))
        if everything:
            out = DATA / f"fresh_grades_{tag}.csv"
            with out.open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(everything[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(everything)
            print(f"per value: {out}")


if __name__ == "__main__":
    main()
