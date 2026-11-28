"""Dummy baseline: a fake pipeline that answers not_found for everything.

Purpose (Phase 0 done criterion 6): prove the scorer works before any real
pipeline exists. It writes an output file in the exact spec format.

    uv run python -m scripts.dummy_baseline --split dev
"""

import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path

from enrichment.normalize import FIELDS

PROJECT = Path(__file__).resolve().parent.parent
RUNS_DIR = PROJECT / "data" / "runs"  # gitignored

FIELD_COLUMNS = ["value", "raw", "status", "evidence", "source", "conflict", "model_confidence"]


def output_columns():
    cols = ["product_id", "detected_model_number", "overall_status", "needs_review", "error"]
    for field in FIELDS:
        cols += [f"{field}_{c}" for c in FIELD_COLUMNS]
    return cols + ["run_id", "model", "prompt_version", "timestamp"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "test"], default="dev")
    split = parser.parse_args().split

    with open(PROJECT / "data" / "golden" / f"{split}_input.csv") as f:
        inputs = list(csv.DictReader(f))

    run_id = f"dummy-{split}"
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    rows = []
    for item in inputs:
        row = {c: "" for c in output_columns()}
        row.update({"product_id": item["product_id"], "overall_status": "done",
                    "needs_review": "false", "run_id": run_id, "model": "dummy",
                    "prompt_version": "none", "timestamp": now})
        for field in FIELDS:
            row[f"{field}_status"] = "not_found"
        rows.append(row)

    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    out = RUNS_DIR / f"{run_id}.csv"
    with open(out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=output_columns())
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {out.relative_to(PROJECT)}")


if __name__ == "__main__":
    main()
