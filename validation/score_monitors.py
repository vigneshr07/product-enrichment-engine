"""Phase 5 (D86), throwaway: the 10 control monitors, Round A against 4b, same products, same scorer.

Round A output: data/validation/round_a_monitors.csv. 4b: data/runs/clean-after-test-page.csv,
the run behind the 93.6% headline, cut to the same 10 products. Both are scored by
enrichment/score.py against the test answer key (with corrections). A product Round A has not
run yet is left out of BOTH, so the two columns always cover the same products.

Prints the scorer's report for each run, then one line per product: right, wrong and blank
values (blank = not filled) in 4b and in Round A, and which page each used.

Run:  uv run python validation/score_monitors.py [other output file, e.g. data/validation/round_b_mon_monitors.csv]
Test products: nothing is tuned on these numbers (D86).
"""

import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "validation"))

from enrichment.score import (calibration, extracted_only, load_answers, print_calibration,  # noqa: E402
                              print_report, score, summarize)
from round_a import DATA, MONITORS  # noqa: E402

ROUND_A = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA / "round_a_monitors.csv"
RUN_4B = ROOT / "data" / "runs" / "clean-after-test-page.csv"


def rows_for(path, ids):
    return [r for r in csv.DictReader(path.open()) if r["product_id"] in ids]


def page_of(row):
    """Short label of the page a row used, from its review reason."""
    m = re.search(r"page: (4b held|4b search-manufacturer|4b search-other|library|no usable page|model name)",
                  row.get("review_reason", ""))
    return {"4b search-manufacturer": "brand site", "4b search-other": "other site", "4b held": "held page",
            "no usable page": "none", "model name": "none"}.get(m.group(1), m.group(1)) if m else "none"


def counts(details, pid):
    c = Counter(d["outcome"] for d in details if d["product_id"] == pid)
    return f"{c['right']:>3} {c['wrong']:>3} {sum(v for k, v in c.items() if k not in ('right', 'wrong')):>3}"


def main():
    if not ROUND_A.exists():
        raise SystemExit(f"no Round A monitor output yet: {ROUND_A}")
    round_a = rows_for(ROUND_A, set(MONITORS))
    ids = {r["product_id"] for r in round_a}
    answers = {pid: a for pid, a in load_answers("test").items() if pid in ids}
    runs = {"4b": rows_for(RUN_4B, ids), "Round A": round_a}
    print(f"{len(ids)} of {len(MONITORS)} control monitors run so far; both columns cover the same {len(ids)}.\n")
    details = {}
    for name, rows in runs.items():
        details[name] = extracted_only(score(rows, answers))
        print(f"===== {name} (without brand) =====")
        print_report(summarize(details[name]), 0)
        print_calibration(calibration(details[name], rows))
        print()
    pages = {name: {r["product_id"]: page_of(r) for r in rows} for name, rows in runs.items()}
    print(f"{'product':<14}{'4b: right wrong blank':>24}   {'page':<11}{'Round A: right wrong blank':>29}   page")
    for pid in sorted(ids):
        print(f"{pid:<14}{counts(details['4b'], pid):>24}   {pages['4b'].get(pid, '-'):<11}"
              f"{counts(details['Round A'], pid):>29}   {pages['Round A'].get(pid, '-')}")


if __name__ == "__main__":
    main()
