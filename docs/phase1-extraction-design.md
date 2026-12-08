# Phase 1 extraction design

**History, kept as agreed.** This is the per-product design VR wrote at the start of Phase 1 (renamed from `extraction-spec.md` on 2026-12-08). Parts have changed since: confidence levels, the review rule, conflicts, the ports split and the manufacturer page tier. **How the engine behaves today: `docs/functional-spec.md`.** Changes and why: `docs/decisions.md`.

Status: v1, agreed 2026-12-02. Designed by VR, reviewed against `docs/requirements.md` (v2). Where this file is more specific, it wins for Phase 1. Field formats, normalization and scoring stay as in `requirements.md`.

**Scope:** the recipe for one product, from one input row to one output row. It runs the same way for every product, with no human in the loop during the run.

**Core principle:** a wrong value is worse than a missing one. The model is one step. Everything else is plain code.

## 1. Context
- Users: content and business teams in an ecommerce company. Not technical.
- All products are monitors. The prompt states this.
- Phase 1 uses only the text in the input file. Outside sources come in Phase 2.

## 2. Input
- CSV with columns: product_id, name (title), description, model_number, gtin, brand.
- Required: product_id and name. Everything else is optional.
- A row missing a required field, or with a duplicate product_id, is skipped and logged with the reason. It never stops the run.
- product_id is stable, so runs can be repeated and compared.

## 3. What the model sees
- Name, description and model number, whichever are present. Brand too, as context.
- GTIN is not shown (a barcode tells the model nothing it can quote).
- A statement that the product is a monitor.
- The field definitions in section 4.
- Instructions: use only the given text. No memory, no assumptions, no borrowing values from variant or sibling models.
- If the description is empty, the model is still called with the other fields.
- Temperature 0. Fixed prompt template with a version number.

## 4. Fields

The model returns the value as written in the text. Code turns it into the format below (see `requirements.md` for the full mapping rules).

| Field | Definition | Format (after code) |
|---|---|---|
| Brand | Copied by code from the brand column, then normalized (DELL becomes Dell). Not extracted by the model. | Name from brand list |
| Screen size | Actual diagonal screen size, not the marketed one | Inches, 1 decimal (cm converted) |
| Refresh rate | Highest refresh rate at the native resolution, without overclock (one number) | Hz, whole number |
| Resolution | Native resolution | `WIDTHxHEIGHT`, e.g. `2560x1440` |
| Color | Physical color of the frame and body, not display color technology | black, white, silver, grey or other |
| Panel type | Display panel technology | IPS, VA, TN, OLED or other |
| Ports | Count per port type: HDMI, DP, USB-C, USB-A, VGA, DVI, Audio. Inputs and outputs both count. | `HDMI:2; DP:1` |
| Dimensions | Physical size **without stand** | `W x H x D` in cm, 1 decimal |

## 5. What the model returns per field
- Value (or empty if the text doesn't say).
- Exact quote from the input text that supports the value.
- No source column: code finds which column the quote is in.
- No confidence score: the model's self-rating is not reliable.
- Output is forced into a fixed JSON schema (structured output).

## 6. Processing steps
1. Read the row (code).
2. Check required fields. Skip and log if missing (code).
3. Build the prompt from the fixed template (code).
4. Call the model with the JSON schema, with a timeout (model).
5. Check the answer matches the schema (code).
6. Evidence check: the quote exists in the input text, and code records which column it came from (code).
7. Value check: the value can be read from the quote. Code normalizes the quote and the value, and they must match (code).
8. Normalize values (code).
9. Assign status and review flag (code).
10. Write the output row with run ID, exact model ID and prompt version (code).

## 7. Confidence
Not computed in Phase 1. Every value that survives steps 6 and 7 has the same checkable facts, so a score would barely vary. Phase 3 designs confidence using measured right and wrong answers from Phase 1. The `model_confidence` column from `requirements.md` is left empty.

## 8. Model-code decoding: dropped (2026-12-02)
Tried as a test (Dell only, screen size from codes like S2719DGF = 27") and removed. It gives the marketed size class, not the actual size (24 vs 23.8), so it turns honest gaps into wrong values; it is inferring (spec rule 5); and rule tables per brand and category don't scale. Phase 2's outside sources solve missing sizes for every brand at once. See decisions.

## 9. Failure handling

| Case | Action |
|---|---|
| Answer not in the right shape | Mark the product `error`, flag for review, continue. No retry (at temperature 0 the same answer comes back; retries are Phase 5). |
| Quote not found in the text | Status `rejected`, value removed, flag for review |
| Quote found, but value can't be read from it | Status `rejected`, value removed, flag for review |
| Value with no quote | Status `rejected`, value removed, flag for review |
| Text doesn't state the field | Status `not_found`. **Not** flagged. |
| Port type named, count not given | Status `partial`, flag for review |
| Model slow (past timeout) | Log it, mark the product `error`, continue |
| Ollama down or unreachable | **Stop the whole run** with a message; no error rows. Start Ollama and rerun the same command to resume. Old "not reachable" error rows are redone on resume. |

One failed product never stops the run.

## 10. Field statuses
`found`, `not_found`, `rejected`, `conflict`, `partial`, `not_applicable` (as in `requirements.md`). In Phase 1 nothing produces `conflict` (it needs two sources; returns in Phase 2).

## 11. Human review
Flag a product when any of these apply:
- Product error.
- Any `rejected`, `conflict` or `partial` field.
- Plus a random 10% of the unflagged products, to catch confident mistakes.

`not_found` alone never flags: the reviewer would see the same text and couldn't fill it either. During Phase 1 learning, all output may be reviewed anyway.

## 12. Run report
After every run, code prints a short report and saves it next to the output file. It uses only the run's own output, no answer key, so it works on real data too. (The scorer's report is separate: it needs the answer key and measures right vs wrong.)

- **Run info:** run ID, model ID, prompt version, start and end time, total time and average seconds per product.
- **Products:** total rows, processed, skipped (with reasons), errors (with reasons), flagged for review.
- **Per field:** how many found, not found, rejected, conflict, partial. Coverage = found / processed.
- **Lists:** product IDs that were skipped, errored, or had a rejected field, so they can be looked up.

## 13. Save as you go, and resume
A run can stop halfway (Mac sleeps, Ollama crashes, Ctrl+C). Finished work must not be lost.
- Each product's output row is written to the file as soon as that product is done, not at the end.
- Rerunning with the same run ID resumes: products already in the output file are skipped, the rest are processed. Nothing is duplicated.
- Resume refuses to continue if the model ID or prompt version differs from the original run, so one output file never mixes two setups.
- A broken last line (stopped mid-write) is ignored and that product is redone.
- Products that ended in `error` stay as they are on resume. To retry them, start a new run.
- The run is started with macOS `caffeinate`, which keeps the Mac awake while it runs.
- Phase 1 needs no network (Ollama is local), so there is no network wait. Pause and wait for the network comes in Phase 2, with hosted models and web pages.

## 14. Experiment
Build one call for all fields first. Then run one call per field on the same products and compare. Choose on measured accuracy, hallucination rate and speed.

## 15. Out of scope for Phase 1
GUI. Web search and outside sources. Agents and judge models. Products other than monitors. Non-English text (skipped and logged). Reading data from images. Confidence scoring. Retries. Network pause and wait (Phase 2).
