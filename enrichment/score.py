"""Score a pipeline output file against the golden set (docs/requirements.md, section 6).

    uv run python -m enrichment.score data/runs/<run>.csv --split dev
    uv run python -m enrichment.score data/runs/<run>.csv --split dev --details details.csv

Each scored unit gets one outcome: right, wrong, not_found or rejected.
Ports are scored per port type; every other field once per product.
A field is skipped for a product when the answer key has no value.
"""

import argparse
import csv
import re
from pathlib import Path

from enrichment.category import CATEGORY
from enrichment.normalize import FIELDS, normalize

PROJECT = Path(__file__).resolve().parent.parent
GOLDEN_DIR = PROJECT / "data" / "golden"
CORRECTIONS_FILE = GOLDEN_DIR / "corrections.csv"
URLS_FILE = PROJECT / "data" / "library_urls.csv"
PAGE_MATCH = re.compile(r"library match on [^;]*?: ([^\s;,]+)")



# ---------- loading ----------

def load_answers(split, corrections_file=CORRECTIONS_FILE):
    """Answer key for a split, with corrections applied, as normalized values."""
    with open(GOLDEN_DIR / f"{split}_answers.csv") as f:
        raw = {r["product_id"]: r for r in csv.DictReader(f)}
    for c in load_corrections(corrections_file):
        if c["product_id"] in raw:
            raw[c["product_id"]][c["field"]] = c["correct_value"]
    return {pid: {field: normalize(field, row[field]) for field in FIELDS}
            for pid, row in raw.items()}


def load_corrections(path):
    if not Path(path).exists():
        return []
    with open(path) as f:
        return list(csv.DictReader(f))


def parse_output(field, text):
    """Pipeline values are already in spec format; numbers may have no unit."""
    text = (text or "").strip()
    if not text:
        return None
    spec = CATEGORY.fields[field]
    if spec["type"] == "number":
        try:
            return int(float(text)) if spec["decimals"] == 0 else round(float(text), spec["decimals"])
        except ValueError:
            return normalize(field, text)
    return normalize(field, text)


# ---------- comparing ----------

def compare(field, got, expected):
    """Return (outcome, error_type) for a filled-in value."""
    if got is None:
        return "wrong", "bad_format"   # filled in, but not a readable value
    spec = CATEGORY.fields[field.split(":")[0]]   # "ports:HDMI" is one kind of the ports field
    if spec["type"] == "number" and spec["decimals"] > 0:
        if abs(got - expected) < 0.5 / 10 ** spec["decimals"]:   # equal at the field's precision
            return "right", ""
        near = "near_miss" in spec and abs(got - expected) <= spec["near_miss"]
        return "wrong", "near_miss" if near else "wrong"
    if spec["type"] == "size3d":
        ok = all(abs(g - e) <= spec["tolerance"] for g, e in zip(got, expected))
        return ("right", "") if ok else ("wrong", "wrong")
    return ("right", "") if got == expected else ("wrong", "wrong")


def empty_outcome(status):
    return "rejected" if status == "rejected" else "not_found"


def score(output_rows, answers):
    """One detail record per scored unit."""
    outputs = {r["product_id"]: r for r in output_rows}
    details = []
    for pid, answer in answers.items():
        row = outputs.get(pid)
        for field in FIELDS:
            expected = answer[field]
            if expected is None:
                continue  # answer key has no value: skip
            status = (row or {}).get(f"{field}_status", "missing_row")
            text = (row or {}).get(f"{field}_value", "")

            if CATEGORY.type_of(field) == "counts":   # scored per kind
                got_ports = normalize(field, text) if text.strip() else None
                for port_type, count in expected.items():
                    if count == 0:
                        continue   # "DVI: 0" = the monitor has none: not a value to extract (VR, 2026-12-15)
                    unit = f"ports:{port_type}"
                    if got_ports is None:            # ports field left empty
                        outcome, err = empty_outcome(status), ""
                    elif port_type not in got_ports:  # ports given, but not this type
                        outcome, err = "not_found", ""
                    else:
                        outcome, err = compare(unit, got_ports[port_type], count)
                    details.append(_detail(pid, unit, count, got_ports and got_ports.get(port_type),
                                           status, outcome, err))
                continue

            if not text.strip():
                outcome, err, got = empty_outcome(status), "", None
            else:
                got = parse_output(field, text)
                outcome, err = compare(field, got, expected)
            details.append(_detail(pid, field, expected, got, status, outcome, err))
    return details


def _detail(pid, unit, expected, got, status, outcome, error_type):
    return {"product_id": pid, "field": unit, "expected": expected, "got": got,
            "status": status, "outcome": outcome, "error_type": error_type}


# ---------- page matches (Phase 2) ----------

def page_matches(output_rows, urls_file=URLS_FILE):
    """(own, other): products matched to a library page, split by whose page it was.

    A page is the product's own when its id is the product's id, or when both rows in
    the URL list point at the same document (one monitor sold under two part codes).
    "other" is a wrong-product match: the target is 0.
    """
    urls = {}
    if Path(urls_file).exists():
        with open(urls_file) as f:
            urls = {r["product_id"]: r["url"].strip() for r in csv.DictReader(f)}
    own, other = [], []
    for row in output_rows:
        match = PAGE_MATCH.search(row.get("review_reason") or "")
        if not match:
            continue
        pid, page = row["product_id"], match.group(1)
        same_document = bool(urls.get(pid)) and urls.get(pid) == urls.get(page)
        (own if page == pid or same_document else other).append((pid, page))
    return own, other


def print_page_matches(own, other):
    if not own and not other:
        return   # a text-only run: no library pages used
    print(f"\nLibrary page matches: {len(own) + len(other)} "
          f"(own page {len(own)}, another product's page {len(other)})")
    for pid, page in other:
        print(f"  WRONG PRODUCT: {pid} matched page {page}")


# ---------- calibration (Phase 3) ----------

LEVEL_ORDER = ["high", "medium", "low", "none"]


def wilson(right, n, z=1.96):
    """95% range for an accuracy measured on n values (Wilson interval).

    With few values the range is wide: 9 right of 9 gives about 70% to 100%, not "100%".
    """
    if n == 0:
        return None, None
    p = right / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def calibration(details, output_rows):
    """Accuracy of filled values per confidence level ("none": the run has no levels)."""
    outputs = {r["product_id"]: r for r in output_rows}
    table = {}
    for d in details:
        if d["outcome"] not in ("right", "wrong"):
            continue
        field = d["field"].split(":")[0]
        lvl = (outputs.get(d["product_id"]) or {}).get(f"{field}_confidence") or "none"
        cell = table.setdefault(lvl, {"filled": 0, "right": 0, "wrong": 0})
        cell["filled"] += 1
        cell[d["outcome"]] += 1
    for cell in table.values():
        cell["accuracy"] = cell["right"] / cell["filled"]
        cell["low_end"], cell["high_end"] = wilson(cell["right"], cell["filled"])
    return {lvl: table[lvl] for lvl in LEVEL_ORDER if lvl in table}


def print_calibration(table):
    if not table or list(table) == ["none"]:
        return   # a run made before Phase 3: no levels
    print(f"\n{'confidence':<12}{'filled':>7}{'right':>7}{'wrong':>7}{'accuracy':>10}   95% range")
    for lvl, c in table.items():
        print(f"{lvl:<12}{c['filled']:>7}{c['right']:>7}{c['wrong']:>7}{c['accuracy'] * 100:>9.1f}%"
              f"   {c['low_end'] * 100:.0f}% to {c['high_end'] * 100:.0f}%")
    print("Per scored value (each port type counts once). The range is how far the accuracy "
          "could be off with this few values.")


# ---------- summarizing ----------

def summarize(details):
    """Metrics per field (ports grouped), plus an overall average of the fields."""
    by_field = {}
    for d in details:
        key = d["field"].split(":")[0]
        by_field.setdefault(key, []).append(d)
    table = {f: _metrics(by_field[f]) for f in FIELDS if f in by_field}
    if table:
        extracted = [m for f, m in table.items() if CATEGORY.type_of(f) != "brand"]
        everything = list(table.values())
        if extracted:
            table["EXTRACTED"] = _average(extracted)
        table["OVERALL"] = _average(everything)
    return table


def _average(metrics):
    """Average of the field rows: each field counts equally."""
    out = {}
    for n in ["hallucination", "accuracy", "coverage", "rejected_rate"]:
        values = [m[n] for m in metrics if m[n] is not None]
        out[n] = sum(values) / len(values) if values else None
    out.update({k: sum(m[k] for m in metrics)
                for k in ["scored", "right", "wrong", "not_found", "rejected", "near_miss"]})
    return out


def extracted_only(details):
    """Details without brand, which is copied from the input and so always right (D78)."""
    return [d for d in details if CATEGORY.type_of(d["field"].split(":")[0]) != "brand"]


def _metrics(rows):
    n = len(rows)
    count = lambda o: sum(1 for r in rows if r["outcome"] == o)
    right, wrong = count("right"), count("wrong")
    return {
        "scored": n, "right": right, "wrong": wrong,
        "not_found": count("not_found"), "rejected": count("rejected"),
        "near_miss": sum(1 for r in rows if r["error_type"] == "near_miss"),
        "hallucination": wrong / n if n else None,
        "accuracy": right / (right + wrong) if (right + wrong) else None,
        "coverage": (right + wrong) / n if n else None,
        "rejected_rate": count("rejected") / n if n else None,
    }


def print_report(table, missing_rows):
    pct = lambda v: "   -" if v is None else f"{v * 100:5.1f}%"
    print(f"{'field':<14}{'scored':>7}{'halluc.':>9}{'accuracy':>10}{'coverage':>10}"
          f"{'rejected':>10}{'near miss':>11}")
    for i, (field, m) in enumerate(table.items()):
        if field in ("EXTRACTED", "OVERALL") and list(table)[i - 1] not in ("EXTRACTED", "OVERALL"):
            print("-" * 71)
        print(f"{field:<14}{m['scored']:>7}{pct(m['hallucination']):>9}{pct(m['accuracy']):>10}"
              f"{pct(m['coverage']):>10}{pct(m['rejected_rate']):>10}{m['near_miss']:>11}")
    print("\nEXTRACTED = average of the fields the engine fills itself: the headline (D78).")
    print("OVERALL = the same with brand, which is copied from the input and always right. "
          "Kept to compare with Phases 1 to 4b.")
    if missing_rows:
        print(f"WARNING: {missing_rows} products had no row in the output (counted as not found).")


def main():
    parser = argparse.ArgumentParser(description="Score a pipeline output file.")
    parser.add_argument("output_file")
    parser.add_argument("--split", choices=["dev", "test"], required=True)
    parser.add_argument("--details", help="also write one row per scored unit to this CSV")
    parser.add_argument("--only-present", action="store_true",
                        help="score only the products in the output file (a sample run, e.g. 20 products)")
    args = parser.parse_args()

    if args.split == "test":
        print("NOTE: scoring the TEST set. Only do this at the end of a phase.\n")

    answers = load_answers(args.split)
    with open(args.output_file) as f:
        output_rows = list(csv.DictReader(f))
    if args.only_present:
        present = {r["product_id"] for r in output_rows}
        answers = {pid: a for pid, a in answers.items() if pid in present}
        print(f"NOTE: scoring only the {len(answers)} products in this file.\n")
    details = score(output_rows, answers)
    missing = len(set(answers) - {r["product_id"] for r in output_rows})
    print_report(summarize(details), missing)
    print_page_matches(*page_matches(output_rows))
    print("\nConfidence, extracted fields only (the headline):")
    print_calibration(calibration(extracted_only(details), output_rows))
    print("\nConfidence with brand (as reported in Phases 3 to 4b):")
    print_calibration(calibration(details, output_rows))

    if args.details:
        with open(args.details, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(details[0]))
            writer.writeheader()
            writer.writerows(details)
        print(f"details written to {args.details}")


if __name__ == "__main__":
    main()
