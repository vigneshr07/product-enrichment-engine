"""Phase 2 strict tier, first slice: manufacturer page + the Phase 1 text answers.

For each product:
  1. Take its Phase 1 output row (text-only answers, from a saved run).
  2. Look up its manufacturer page in the library (identity check in library.py).
     No exact match: the Phase 1 row stays as it is.
  3. Exact match: ask the model again with only the page text (plus brand and
     model number), through the same checks as Phase 1 (quote first, quote must
     be in the text, value must be readable from the quote).
  4. Merge per field (decisions 2026-12-06):
       page found, text not found        -> page value
       page found, text found, same      -> page value
       page found, text found, different -> page value, status `conflict`,
                                            text value kept in the conflict column
       page not found                    -> text value as before
       page rejected or partial, text not found -> page status (flagged for review)
  5. Flag for review: error, rejected, partial or conflict; a page error (too long, timeout);
     an ambiguous match; a page that lists several models (library mode, nothing filled
     from it); a fuzzy "possible match" (library mode: embedding search when the strict
     tier found no page; review only, never fills fields). Plus the same random 10%
     of unflagged products as Phase 1 (picked by product ID, so reruns agree).

Page lookup (--lookup):
  id       the product's own page from our URL list, confirmed by the identity check
  library  library search (decisions 2026-12-07): the one page in the whole library
           whose head carries the model name as a whole code; two or more = ambiguous,
           flagged for review. With --answers-from, a saved answer is replayed only
           when the same page is chosen; a different page gets a real model call.

All products in the split are processed. Rows are written as they finish; rerunning
with the same --run-id resumes (rows already in the output file are skipped).

Run:     uv run python -m enrichment.page_tier --from dev-p3-fix2 --run-id dev-page-c
Replay:  ... --run-id dev-page-b --answers-from dev-page-a   (same page answers, new checks)
"""

import argparse
import csv
from pathlib import Path

from enrichment import llm
from enrichment.category import CATEGORY
from enrichment.confidence import add_levels, review_by_level
from enrichment.extract import FIELD_COLUMNS, process_row
from enrichment.fuzzy import FuzzyIndex, suggestion
from enrichment.library import build_index, library_page_for, page_for
from enrichment.normalize import FIELDS
from enrichment.prompt import PROMPT_VERSION
from enrichment.run import RUNS_DIR, SavedAnswers, random_review, read_done, write_rows

INPUTS = {"dev": Path("data/golden/dev_input.csv"), "test": Path("data/golden/test_input.csv")}
FLAG_STATUSES = {"partial", "conflict"}   # rejected: see confidence.review_by_level (VR, 2026-12-08)
NO_MATCH = ("model name", "no model name")   # strict tier found no page: the fuzzy tier may suggest one


def _field(row, field):
    return {c: row.get(f"{field}_{c}", "") for c in FIELD_COLUMNS}


def merge(text_out, page_out):
    """One output row: text answers, overridden field by field by the page answers."""
    out = dict(text_out)
    for field in FIELDS:
        if CATEGORY.type_of(field) == "brand":
            continue   # brand is copied from the input, same in both
        page, text = _field(page_out, field), _field(text_out, field)
        if page["status"] == "found":
            chosen = dict(page)
            if text["status"] == "found" and text["value"] != page["value"]:
                chosen.update(status="conflict", conflict=f"text: {text['value']}")
        elif text["status"] == "found":
            chosen = text
        elif page["status"] in ("rejected", "partial"):
            chosen = page
        else:
            chosen = text
        for c, v in chosen.items():
            out[f"{field}_{c}"] = v
    for c in ("seconds", "prompt_tokens", "answer_tokens", "model_answer", "timestamp"):
        out[c] = page_out[c]
    return out


def flag(out, notes):
    """Recompute the review flag from the merged field statuses."""
    flagged = [f for f in FIELDS if out.get(f"{f}_status") in FLAG_STATUSES]
    reasons = [f"{f}: {out[f + '_status']}" for f in FIELDS
               if out.get(f"{f}_status") in FLAG_STATUSES | {"rejected"}]   # rejected: listed, decided later
    if out.get("overall_status") == "error":
        reasons.insert(0, "error")
    out["needs_review"] = "true" if flagged or out.get("overall_status") == "error" else "false"
    out["review_reason"] = "; ".join(reasons + notes)
    return out


def saved_page_error(saved, pid):
    """The page error stored in a saved page-tier row, or "" (replay must repeat it)."""
    reason = saved.stored.get(pid, {}).get("review_reason", "")
    return reason.split("page error: ", 1)[1] if "page error: " in reason else ""


def _raise(message):
    def ask(prompt):
        raise llm.LLMError(f"replayed: {message}")
    return ask


def main():
    parser = argparse.ArgumentParser(description="Strict page tier on top of a Phase 1 run.")
    parser.add_argument("--from", dest="source_run", required=True, help="Phase 1 run id")
    parser.add_argument("--model", help=f"Ollama model name (default {llm.MODEL})")
    parser.add_argument("--think", action="store_true", help="let a thinking model think (Phase 4 thinking run)")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--limit", type=int, help="only the first N products of the split (must match the --from run)")
    parser.add_argument("--split", default="dev", choices=["dev", "test"])
    parser.add_argument("--answers-from", help="replay saved page answers from this page-tier run")
    parser.add_argument("--lookup", default="id", choices=["id", "library"])
    parser.add_argument("--no-fuzzy", action="store_true", help="library mode: skip the fuzzy tier")
    args = parser.parse_args()
    llm.use_model(args.model, args.think)

    inputs = {r["product_id"]: r for r in csv.DictReader(INPUTS[args.split].open())}
    with open(RUNS_DIR / f"{args.source_run}.csv", newline="") as f:
        text_rows = {r["product_id"]: r for r in csv.DictReader(f)}
    ids = list(inputs)[:args.limit] if args.limit else list(inputs)

    saved = SavedAnswers(args.answers_from) if args.answers_from else None
    index = build_index() if args.lookup == "library" else None
    fuzzy = FuzzyIndex(index) if index is not None and not args.no_fuzzy else None
    run_info = {"run_id": args.run_id, "model": saved.model if saved else llm.model_id(),
                "prompt_version": PROMPT_VERSION + "-page"}
    out_path = RUNS_DIR / f"{args.run_id}.csv"
    done = {r["product_id"] for r in read_done(out_path, run_info)}
    todo = [pid for pid in ids if pid not in done]
    print(f"run {args.run_id}: {len(ids)} products, {len(done)} already done, {len(todo)} to do")
    for pid in todo:
        row, text_out = inputs[pid], dict(text_rows[pid])
        text_out.update(run_id=args.run_id, prompt_version=run_info["prompt_version"])
        if index is None:
            page_text, reason = page_for(row)
            page_id = pid if page_text is not None else None
        else:
            page_text, reason, page_id = library_page_for(row, index)
        if page_text is None:
            notes = [f"page: {reason}"]
            possible = suggestion(fuzzy, row["name"]) if fuzzy and reason.startswith(NO_MATCH) else ""
            if possible:
                notes.append(possible)   # fuzzy tier: review only, never fills fields
            out = add_levels(flag(text_out, notes))
            if reason.startswith(("ambiguous", "several models")) or possible:
                out["needs_review"] = "true"
        else:
            page_row = {"product_id": pid, "brand": row["brand"],
                        "model_number": row["model_number"], "page": page_text}
            ask = saved.for_row(page_row) if saved and page_id == pid else llm.ask
            saved_error = saved_page_error(saved, pid) if saved and page_id == pid else ""
            if saved_error:
                ask = _raise(saved_error)   # the saved row holds the text answer, not a page answer
            page_out = process_row(page_row, ask, run_info)
            if page_out["overall_status"] == "error":
                out = add_levels(flag(text_out, [f"page: {reason}", f"page error: {page_out['error']}"]))
                out["needs_review"] = "true"   # a page we couldn't read is never silent (VR, 2026-12-07)
            else:
                out = add_levels(flag(merge(text_out, page_out), [f"page: {reason}"]), page_found=True)
        review_by_level(out)
        if out["overall_status"] == "done" and out["needs_review"] == "false" \
                and random_review(pid):
            out["needs_review"] = "true"
            out["review_reason"] = "; ".join(filter(None, [out["review_reason"], "random 10%"]))
        write_rows(out_path, [out])
        changed = [f for f in FIELDS if out[f"{f}_value"] != text_out.get(f"{f}_value")
                   or out[f"{f}_status"] != text_out.get(f"{f}_status")]
        print(f"{row['brand']:8} {reason:45} changed: {', '.join(changed) or '-'}"
              f"  {out['seconds'] or ''} s")
    print(f"output: {out_path}")


if __name__ == "__main__":
    main()
