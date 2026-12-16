"""Phase 5 (D92), throwaway: the same table for several Round B runs, side by side.

Per category and overall: accuracy, coverage, filled, rejected, high/medium/low, review/publish,
and wrong values that went out unseen. The 30 new products are graded against VR's answer key
(validation/score_round_b.py rules); the 10 test monitors against the Icecat answer key
(enrichment/score.py), pooled per value like the 30.

Run:  uv run python validation/compare_fixes.py base fix
      (tags of data/validation/round_b_<tag>_<category>.csv; monitors use round_b_<tag>_monitors.csv)
"""

import csv
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "validation"))

import score_round_b as S  # noqa: E402

DATA = ROOT / "data" / "validation"
CATS = ["headphones", "tshirts", "bookcases"]


def thirty(tag):
    key, out = S.load_key(), {}
    for cat in CATS:
        rows = list(csv.DictReader((DATA / f"round_b_{tag}_{cat}.csv").open()))
        c = Counter()
        for row in rows:
            pid = row["product_id"]
            review = row["needs_review"] == "true"
            c["review" if review else "publish"] += 1
            for field, expected in key[pid].items():
                got = row.get(f"{field}_value", "").strip()
                c["slots"] += 1
                if row.get(f"{field}_status") == "rejected":
                    c["rejected"] += 1
                if not got:
                    if expected.lower() != "unknown":
                        c["knowable"] += 1
                    continue
                c["filled"] += 1
                c[row.get(f"{field}_confidence") or "none"] += 1
                outcome = S.grade(field, got, expected)
                if outcome == "unverifiable":
                    c["unverifiable"] += 1
                    continue
                c["knowable"] += 1
                c["right" if outcome == "right" else "bad"] += 1
                if outcome != "right" and not review:
                    c["unseen"] += 1
        out[cat] = c
    return out


MONITOR_CODE = """
import csv, json, sys
from collections import Counter
sys.path.insert(0, '.')
from enrichment.score import load_answers, score, extracted_only
rows = list(csv.DictReader(open(sys.argv[1])))
ans = {p: a for p, a in load_answers('test').items() if p in {r['product_id'] for r in rows}}
d = extracted_only(score(rows, ans))
review = {r['product_id']: r['needs_review'] == 'true' for r in rows}
c = Counter(x['outcome'] for x in d)
fields = [k[:-6] for k in rows[0] if k.endswith('_value') and not k.startswith('brand')]
out = {'right': c['right'], 'bad': c['wrong'], 'knowable': len(d),
       'unseen': sum(1 for x in d if x['outcome'] == 'wrong' and not review[x['product_id']]),
       'slots': len(rows) * len(fields),
       'filled': sum(1 for r in rows for f in fields if r[f + '_value']),
       'rejected': sum(1 for r in rows for f in fields if r.get(f + '_status') == 'rejected'),
       'review': sum(review.values()), 'publish': sum(not v for v in review.values())}
for lv in ('high', 'medium', 'low'):
    out[lv] = sum(1 for r in rows for f in fields if r[f + '_value'] and r[f + '_confidence'] == lv)
print(json.dumps(out))
"""


def monitors(tag):
    import json
    path = DATA / f"round_b_{tag}_monitors.csv"
    if not path.exists():
        return None
    res = subprocess.run(["uv", "run", "python", "-c", MONITOR_CODE, str(path)], cwd=ROOT,
                         capture_output=True, text=True, env={**__import__("os").environ, "ENRICH_FIXES": ""})
    if res.returncode:
        raise SystemExit(res.stderr)
    return Counter(json.loads(res.stdout.strip().splitlines()[-1]))


def line(name, c):
    filled_graded = c["right"] + c["bad"]
    acc = c["right"] / filled_graded if filled_graded else 0
    cov = c["right"] / c["knowable"] if c["knowable"] else 0
    return (f"{name:<11}{acc:>6.0%} ({c['right']}/{filled_graded}){'':<1}{cov:>6.0%} ({c['right']}/{c['knowable']})"
            f"{c['filled']:>5}/{c['slots']:<4}{c['rejected']:>5}{c['high']:>6}{c['medium']:>5}{c['low']:>5}"
            f"{c['review']:>7}{c['publish']:>8}{c['unseen']:>8}")


def main():
    for tag in sys.argv[1:]:
        cats = thirty(tag)
        mon = monitors(tag)
        if mon is not None:
            cats["monitors"] = mon
        print(f"\n===== {tag} =====")
        print(f"{'':<11}{'accuracy':>16}{'coverage':>15}{'filled':>10}{'rej':>5}{'high':>6}{'med':>5}{'low':>5}"
              f"{'review':>7}{'publish':>8}{'unseen':>8}")
        total = Counter()
        for name, c in cats.items():
            print(line(name, c))
            total.update(c)
        print(line("all", total))


if __name__ == "__main__":
    main()
