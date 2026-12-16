"""Phase 5 Round B (D90), throwaway: set the matcher's pass mark on labeled dev monitor pages.

Labels: validation/labels/dev_monitor_pages.csv (Claude, 2026-12-16; 1 = the page is about our
model, possibly with siblings; 0 = another model, a listing or unrelated). Dev monitors only:
never the 30 Phase 5 products or the 10 test monitors.

For each pass mark: accepted pages, how many are right (precision), and how many of the right
pages are accepted (recall). We want precision first: a wrong page puts wrong values out.
Run:  uv run python validation/tune_pass_mark.py
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from enrichment import matching as mt  # noqa: E402  (monitors: the default category)
from enrichment.library import LIBRARY_4B_DIR  # noqa: E402
from enrichment.page_verify import parts  # noqa: E402

LABELS = ROOT / "validation" / "labels" / "dev_monitor_pages.csv"


def main():
    inputs = {r["product_id"]: r for r in csv.DictReader((ROOT / "data/golden/dev_input.csv").open())}
    labeled = list(csv.DictReader(LABELS.open()))
    names = {}
    for r in labeled:   # the corpus for word rarity: the names of all labeled pages
        body = (LIBRARY_4B_DIR / r["file"]).read_bytes()
        head, text = parts(body)
        names[r["file"]] = (head, text, body[:5] == b"%PDF-")
    mt.use_corpus(" ".join(mt.name_segments(*v)) for v in names.values())
    scored = []
    for r in labeled:
        body = (LIBRARY_4B_DIR / r["file"]).read_bytes()
        head, text = parts(body)
        s = mt.score(inputs[r["product_id"]], head, text, r["url"], body[:5] == b"%PDF-")
        scored.append((s["score"], int(r["label"]), r["n"], s["why"], r["old_result"]))
    right = sum(lab for _, lab, *_ in scored)
    print(f"{len(scored)} pages, {right} labeled ours\n")
    print(f"{'pass mark':>9} {'accepted':>9} {'wrong':>6} {'precision':>10} {'recall':>7}")
    for mark in [0.4, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9]:
        acc = [x for x in scored if x[0] >= mark]
        wrong = sum(1 for x in acc if x[1] == 0)
        ok = len(acc) - wrong
        print(f"{mark:>9} {len(acc):>9} {wrong:>6} {ok / len(acc) if acc else 0:>10.1%} {ok / right:>7.1%}")
    old = [x for x in scored if x[4].startswith("usable")]
    print(f"\nold rules (4b 'usable'): accepted {len(old)}, wrong {sum(1 for x in old if x[1] == 0)}")
    print("\nwrong pages scoring 0.5 or more, and right pages below 0.6:")
    for sc, lab, n, why, old_r in sorted(scored):
        if (lab == 0 and sc >= 0.5) or (lab == 1 and sc < 0.6):
            print(f"  #{n:>3} label {lab} score {sc:.2f} [{old_r[:12]}] {why[:120]}")


if __name__ == "__main__":
    main()
