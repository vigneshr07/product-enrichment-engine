"""Break-it test on the real library (Phase 2 done criterion 6).

For every product the strict tier matches, remove that product's own page from the
library and search again. The result must be "not found" or "review" (ambiguous,
several models, a fuzzy possible match), never another page that fills fields.

Run: uv run python -m enrichment.break_it --split dev
"""

import argparse
import csv

from enrichment.fuzzy import FuzzyIndex, suggestion
from enrichment.library import build_index, library_page_for
from enrichment.page_tier import INPUTS


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    args = parser.parse_args()
    rows = list(csv.DictReader(INPUTS[args.split].open()))
    index = build_index()
    fuzzy = FuzzyIndex(index)
    tested, filled_wrong, review, not_found = 0, [], 0, 0
    for row in rows:
        text, reason, page_id = library_page_for(row, index)
        if text is None:
            continue
        tested += 1
        without = [entry for entry in index if entry[0] != page_id]
        text2, reason2, page2 = library_page_for(row, without)
        if text2 is not None:
            filled_wrong.append(f"{row['product_id']} -> {page2}")
            continue
        possible = suggestion(fuzzy, row["name"], exclude={page_id}) if reason2.startswith(("model name", "no model")) else ""
        if reason2.startswith(("ambiguous", "several")) or possible:
            review += 1
        else:
            not_found += 1
    print(f"{args.split}: {tested} products matched; own page removed, then:")
    print(f"  not found {not_found}, review {review}, filled from another page {len(filled_wrong)}")
    for line in filled_wrong:
        print("  WRONG:", line)


if __name__ == "__main__":
    main()
