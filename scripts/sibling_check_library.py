"""Run the D67 sibling check over the Phase 2 library pages that golden products use today.

Reads saved files only (no network). For every golden product whose page passes the
identity check (the 72: 38 dev, 34 test), prints whether the page head shows another
part code or version tag of the same family. Flagged pages are checked by hand after.

Run:  uv run python scripts/sibling_check_library.py
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from enrichment.library import build_index, library_page_for  # noqa: E402
from enrichment.page_checks import sibling_sign  # noqa: E402


def main():
    index = build_index()
    heads = {page_id: head for page_id, head, _ in index}
    checked, flagged = 0, []
    for split in ("dev", "test"):
        for row in csv.DictReader(Path(f"data/golden/{split}_input.csv").open()):
            text, reason, page_id = library_page_for(row, index)
            if text is None:
                continue
            checked += 1
            sign = sibling_sign(row, heads[page_id])
            if sign:
                flagged.append((split, row["product_id"], row["name"], page_id, sign,
                                " ".join(heads[page_id].split())[:120]))
    print(f"pages checked: {checked}; flagged as possible sibling: {len(flagged)}")
    for split, pid, name, page_id, sign, head in flagged:
        print(f"\n{split} {pid} {name}\n  page {page_id}: {sign}\n  head: {head}")


if __name__ == "__main__":
    main()
