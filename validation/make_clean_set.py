"""Phase 6b clean test: the 40 products and their answer key.

  10 monitors: drawn at random (seed below) from the 90 test monitors of the golden set that no
               Phase 5 or 6 run has used (the 10 of D86 are left out). Held out, not untouched:
               all were scored in Phases 3 to 4b. Input as in the golden set: name, description,
               model number. Key: Icecat's values with our corrections, as in Phase 4.
  30 others:   picked, and their key made from the makers' own pages, by a separate helper that
               never saw this code, its runs or its pages (validation/labels/clean_new30_*.csv,
               as delivered). Titles only, like the fresh 45.

Writes validation/products_clean.csv and validation/labels/answer_key_clean.csv (same columns as
answer_key_75.csv, so validation/score_fresh.py --key grades it by the same rules).

Run:  uv run python validation/make_clean_set.py
"""
import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "validation")]
import round_a as ra  # noqa: E402
from enrichment.score import load_answers  # noqa: E402

SEED, MONITORS = 20261226, 10
LABELS = ROOT / "validation" / "labels"
NEW_PRODUCTS, NEW_KEY = LABELS / "clean_new30_products.csv", LABELS / "clean_new30_key.csv"
FIELDS = ["product_id", "category", "name", "brand", "model_number", "description", "gtin"]   # gtin: as the D86 monitors had it


def as_text(field, value):
    """A key value in the form the tool writes it; None is "unknown" (not graded)."""
    if value is None or value == "":
        return "unknown"
    if field == "ports":
        return "; ".join(f"{kind}:{n}" for kind, n in value.items()) or "unknown"
    if field == "dimensions":
        return " x ".join(f"{side:.2f}" for side in value)
    return str(value)


def main():
    test = {r["product_id"]: r for r in csv.DictReader((ROOT / "data" / "golden" / "test_input.csv").open())}
    unused = sorted(set(test) - set(ra.MONITORS))
    drawn = sorted(random.Random(SEED).sample(unused, MONITORS))
    products = [{**{f: test[p].get(f, "") for f in FIELDS}, "category": "monitors"} for p in drawn]
    answers = load_answers("test")
    key = [{"product_id": p, "field": field, "value": as_text(field, value), "source": "Icecat (golden test set)",
            "notes": ""} for p in drawn for field, value in answers[p].items() if field != "brand"]
    if NEW_PRODUCTS.exists():
        products += [{**r, "gtin": ""} for r in csv.DictReader(NEW_PRODUCTS.open())]
        key += list(csv.DictReader(NEW_KEY.open()))
    with (ROOT / "validation" / "products_clean.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(products)
    with (LABELS / "answer_key_clean.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["product_id", "field", "value", "source", "notes"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(key)
    known = sum(r["value"].strip().lower() != "unknown" for r in key)
    print(f"{len(products)} products, {len(key)} key cells, {known} known")


if __name__ == "__main__":
    main()
