"""Run the pipeline over a whole input file (docs/phase1-extraction-design.md, sections 12 and 13).

    caffeinate -i uv run python -m enrichment.run data/golden/dev_input.csv --run-id dev-p1-a

- Each product's row is written the moment it is done (save as you go).
- Rerunning with the same --run-id resumes: products already in the output
  file are skipped. Resume refuses if the model or prompt version changed.
- A random 10% of unflagged products is flagged for review. "Random" is
  decided by the product ID, so a rerun always picks the same products.
- At the end, a run report is printed and saved next to the output file.

Output: data/runs/<run-id>.csv and data/runs/<run-id>-report.txt (gitignored).
"""

import argparse
import csv
import hashlib
import json
import os
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

from enrichment import llm
from enrichment.confidence import add_levels, review_by_level
from enrichment.extract import output_columns, process_row, skipped_row
from enrichment.normalize import FIELDS
from enrichment.prompt import PROMPT_VERSION

PROJECT = Path(__file__).resolve().parent.parent
RUNS_DIR = PROJECT / "data" / "runs"
RANDOM_REVIEW_PERCENT = 10


class ResumeError(Exception):
    pass


def random_review(product_id):
    """Same answer every time for the same product: about 10% say yes."""
    digest = hashlib.sha256(product_id.encode()).hexdigest()
    return int(digest, 16) % 100 < RANDOM_REVIEW_PERCENT


def read_done(out_path, run_info):
    """Rows already finished in this run. A broken last line is dropped."""
    if not out_path.exists():
        return []
    with open(out_path, newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if reader.fieldnames and reader.fieldnames != output_columns():
        raise ResumeError(f"{out_path.name} was made by a version with other columns. "
                          f"Use a new --run-id instead of mixing two layouts in one file.")
    complete = [r for r in rows if r.get("timestamp")]   # last column filled = row complete
    # Rows that failed only because Ollama was down are redone, not kept as errors.
    complete = [r for r in complete if not (r["overall_status"] == "error"
                and r["error"].startswith(llm.UNAVAILABLE_PREFIX))]
    for r in complete:
        for key in ("model", "prompt_version"):
            if r[key] != run_info[key]:
                raise ResumeError(
                    f"{out_path.name} was made with {key} {r[key]!r}, now {run_info[key]!r}. "
                    f"Use a new --run-id instead of mixing two setups in one file.")
    if len(complete) != len(rows):   # rewrite without broken or outage rows
        write_rows(out_path, complete, mode="w")
    return complete


def write_rows(out_path, rows, mode="a"):
    new_file = mode == "w" or not out_path.exists()
    with open(out_path, mode, newline="") as f:
        writer = csv.DictWriter(f, fieldnames=output_columns())
        if new_file:
            writer.writeheader()
        writer.writerows(rows)
        f.flush()
        os.fsync(f.fileno())   # really on disk, even if the Mac loses power next


def check_rows(inputs):
    """Split input rows into (to process, log lines). Skips are logged, never fatal."""
    seen, ok, log = set(), [], []
    for number, row in enumerate(inputs, start=2):   # line 1 is the header
        pid = (row.get("product_id") or "").strip()
        if not pid:
            log.append(f"line {number}: skipped, no product_id")
            continue
        if pid in seen:
            log.append(f"line {number}: skipped, duplicate product_id {pid}")
            continue
        seen.add(pid)
        ok.append(row)
    return ok, log


def run(input_path, run_id, ask, model_id, limit=None, out_dir=RUNS_DIR, quiet=False):
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{run_id}.csv"
    run_info = {"run_id": run_id, "model": model_id, "prompt_version": PROMPT_VERSION}

    with open(input_path, newline="") as f:
        inputs, skip_log = check_rows(list(csv.DictReader(f)))
    if limit:
        inputs = inputs[:limit]

    done_ids = {r["product_id"] for r in read_done(out_path, run_info)}
    todo = [r for r in inputs if r["product_id"] not in done_ids]
    started = datetime.now()
    say = (lambda *a: None) if quiet else print
    say(f"run {run_id}: {len(inputs)} products, {len(done_ids)} already done, {len(todo)} to do")

    errors = 0
    for i, row in enumerate(todo, start=1):
        if not (row.get("name") or "").strip():
            out = skipped_row(row, run_info, "no name")
        else:
            t = time.monotonic()
            row_ask = ask.for_row(row) if hasattr(ask, "for_row") else ask
            try:
                out = review_by_level(add_levels(process_row(row, row_ask, run_info)))   # text only: no page
            except llm.LLMUnavailable as error:
                say(f"\nSTOPPED at {len(done_ids) + i - 1} of {len(inputs)}: {error}\n"
                    f"Nothing is lost. Start Ollama (`ollama serve`) and run the same "
                    f"command again to resume.")
                raise
            if out["overall_status"] == "done" and out["needs_review"] == "false" \
                    and random_review(row["product_id"]):
                out["needs_review"] = "true"
                out["review_reason"] = "; ".join(filter(None, [out["review_reason"], "random 10%"]))
        errors += out["overall_status"] == "error"
        write_rows(out_path, [out])
        say(f"  {len(done_ids) + i} of {len(inputs)} done, {errors} errors"
            f"  ({row['product_id']}, {out['overall_status']}, {out['seconds'] or '-'} s)")

    report = make_report(out_path, run_info, skip_log, started, datetime.now())
    report_path = out_dir / f"{run_id}-report.txt"
    report_path.write_text(report)
    say("\n" + report)
    say(f"output: {out_path}\nreport: {report_path}")
    return out_path


def make_report(out_path, run_info, skip_log, started, ended):
    with open(out_path, newline="") as f:
        rows = list(csv.DictReader(f))
    status = Counter(r["overall_status"] for r in rows)
    processed = [r for r in rows if r["overall_status"] == "done"]
    seconds = [float(r["seconds"]) for r in rows if r["seconds"]]
    lines = [
        f"RUN REPORT  {run_info['run_id']}",
        f"model {run_info['model']}  prompt {run_info['prompt_version']}",
        f"this session: {started:%Y-%m-%d %H:%M} to {ended:%H:%M} "
        f"({(ended - started).total_seconds() / 60:.1f} min)",
        f"average model time per product: "
        f"{sum(seconds) / len(seconds):.1f} s" if seconds else "average model time: -",
        "",
        f"products in output: {len(rows)}   processed: {status['done']}   "
        f"skipped: {status['skipped'] + len(skip_log)}   errors: {status['error']}   "
        f"flagged for review: {sum(r['needs_review'] == 'true' for r in rows)}",
        "",
        f"{'field':<14}{'found':>7}{'not found':>11}{'rejected':>10}"
        f"{'conflict':>10}{'partial':>9}{'coverage':>10}",
    ]
    for field in FIELDS:
        c = Counter(r[f"{field}_status"] for r in processed)
        coverage = (c["found"] + c["conflict"] + c["partial"]) / len(processed) if processed else 0
        lines.append(f"{field:<14}{c['found']:>7}{c['not_found']:>11}{c['rejected']:>10}"
                     f"{c['conflict']:>10}{c['partial']:>9}{coverage * 100:>9.0f}%")
    lines.append("coverage = filled in / processed. Says nothing about right or wrong.")

    def ids(test):
        return ", ".join(r["product_id"] for r in rows if test(r)) or "none"
    lines += ["",
              "skipped in input: " + ("; ".join(skip_log) or "none"),
              "skipped: " + ids(lambda r: r["overall_status"] == "skipped"),
              "errors: " + ("; ".join(f"{r['product_id']} ({r['error']})"
                                      for r in rows if r["overall_status"] == "error") or "none"),
              "with a rejected field: " + ids(lambda r: any(
                  r[f"{f}_status"] == "rejected" for f in FIELDS))]
    return "\n".join(lines) + "\n"


class SavedAnswers:
    """Replays the model answers stored in an earlier run, instead of asking the model.

    Used after fixing checks or normalization: same model answers, new code,
    seconds instead of minutes. Answers are matched by product ID.
    """

    def __init__(self, run_id, out_dir=RUNS_DIR):
        with open(out_dir / f"{run_id}.csv", newline="") as f:
            self.stored = {r["product_id"]: r for r in csv.DictReader(f)}
        self.run_id = run_id
        self.model = next(iter(self.stored.values()))["model"]

    def for_row(self, row):
        saved = self.stored.get(row["product_id"], {}).get("model_answer")

        def ask(prompt):
            if not saved:
                raise llm.LLMError(f"no saved answer for {row['product_id']} in {self.run_id}")
            return {"answer": json.loads(saved), "seconds": 0.0}
        return ask


def main():
    parser = argparse.ArgumentParser(description="Run the extraction pipeline.")
    parser.add_argument("input_file")
    parser.add_argument("--model", help=f"Ollama model name (default {llm.MODEL})")
    parser.add_argument("--think", action="store_true", help="let a thinking model think (Phase 4 thinking run)")
    parser.add_argument("--run-id", required=True, help="same id again = resume")
    parser.add_argument("--limit", type=int, help="only the first N products (quick checks)")
    parser.add_argument("--answers-from", help="replay saved model answers from this run id")
    args = parser.parse_args()
    llm.use_model(args.model, args.think)
    try:
        if args.answers_from:
            saved = SavedAnswers(args.answers_from)
            run(args.input_file, args.run_id, saved, saved.model, args.limit)
        else:
            run(args.input_file, args.run_id, llm.ask, llm.model_id(), args.limit)
    except (ResumeError, llm.LLMError) as error:
        raise SystemExit(f"stopped: {error}")


if __name__ == "__main__":
    main()
