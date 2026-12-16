# Functional spec: how the engine behaves

Status: written 2026-12-08, at the end of Phase 3. Describes the engine **as built today**, not as planned. When a change alters behavior, update this file in the same commit.

**Which doc answers what:**
- `docs/requirements.md`: what the engine must produce, and how it is scored.
- This file: what it does in each situation, what limits it, what a change touches, and which requirements are built.
- `docs/decisions.md`: why each choice was made (IDs like D43 below point there).
- `docs/assumptions.md`: what is taken as true without proof (numbers like #12 point there).

## 1. Users and use cases

| Who | What they do | What they need from the engine |
|---|---|---|
| Catalog or content team | Hand over a file of products, get it back with fields filled | Values they can publish without checking each one; honest blanks; a short list of products to look at |
| Reviewer | Works through the products flagged for review | Why each product was flagged, the quote and source behind each value, the confidence level |
| Builder (today: VR and Claude Code) | Changes a rule, adds a category, compares models | Replay without model calls, a scorer, and a clear view of what a change touches (section 5) |

Today there is no user interface: everything runs from the command line, CSV in and CSV out. A simple UI is parked (`docs/requirements.md`, "Later").

## 2. How a run flows

1. **Text tier:** `python -m enrichment.run <input.csv> --run-id <name>`. One model call per product on the seller text. Writes `data/runs/<name>.csv` and a run report next to it.
2. **Finding pages (Phase 4b, run once before the page tier, not per run):** `python -m enrichment.page_search` (two Tavily searches per product: the brand's own sites, then the open web; a looser second search with `--loose` for products still without a page) writes candidate addresses; `python -m enrichment.page_verify --staged` downloads them (manufacturer first, stop at the first usable page, else at most 3 other pages) and checks each one. Pages are saved in `data/library_4b/`, results in `data/library_4b_status.csv`.
3. **Page tier:** `python -m enrichment.page_tier --from <text run> --run-id <name> --lookup library --with-4b`. For each product, takes the manufacturer library page; if there is none, the best checked 4b page (manufacturer first, then most specs); if there is none, a held short-code page as a last resort. Extracts from the page with the same checks, merges with the text answers, gives each value a confidence level and decides review.
4. **Scoring** (golden set only): `python -m enrichment.score <output.csv> --split dev`. Compares against the hidden answer key.

`--answers-from <run>` replays saved model answers through the current code: no model calls, results in seconds. Every rule change is measured this way (D20).

## 3. What the engine does in each situation

### Input rows

| Situation | What the engine does | What the user sees |
|---|---|---|
| No `product_id` | Row skipped, run continues | Listed in the run report: "line N: skipped, no product_id" |
| No `name` | Row skipped, run continues | Output row with `overall_status = skipped` |
| Duplicate `product_id` | Second row skipped | Listed in the run report |
| Empty description | Processed with the other columns | Usually fewer fields filled |
| No model number | Processed; the page search takes the model name from the title | Nothing special |
| Text not in English | **Not detected.** Processed like English text | Nothing; see the gap in section 6 |

### Model calls and runs

| Situation | What the engine does | What the user sees |
|---|---|---|
| Answer not in the expected shape | Product marked `error`; no retry (at temperature 0 the same answer would come back) | `overall_status = error`, `needs_review = true` |
| Model takes longer than 120 s | Product marked `error`, run continues | Same as above, with "timed out" in `error` |
| Prompt plus answer reach the context limit (8,192 tokens) | Product marked `error`, never a quietly cut answer (D21) | "context too small" in `error` |
| Ollama not running | **Whole run stops** with a message; no error rows written (D27) | "STOPPED at N of M ... run the same command again to resume" |
| Run stopped halfway (Ctrl+C, Mac asleep, crash) | Rerun with the same run ID resumes: finished products kept, the rest processed, a half-written last line redone (D18) | "N already done, M to do" |
| Same run ID, but a file with other columns (made by an older version) | Refuses to resume (D78) | "stopped: ..." message |
| Same run ID, but a different model or prompt version | Refuses to resume, so one file never mixes two setups | "stopped: ..." message |
| Unknown category in `ENRICH_CATEGORY` | Stops at start | "unknown category 'x'; known: monitors" |

### Values, field by field

| Situation | Status | Flags the product? |
|---|---|---|
| The text doesn't state the field | `not_found`, blank | No: a reviewer couldn't fill it either |
| The model's quote is not in the source text | `rejected`, value removed | Only under the review rule (section 3, Review) |
| The quote is real but doesn't say the value | `rejected` | Same |
| The value breaks a field rule: dimensions with stand, a resolution that doesn't fit a stated aspect ratio, a refresh rate quote naming another resolution, a color that names no color | `rejected` | Same |
| A port type named without a count | `partial` | Yes |
| A color quote naming two or more base colors | `partial` | Yes |
| Panel type other than IPS, VA, TN or OLED | `not_found` | No (noted in `review_reason`) |
| A port count of 0 with no quote | Ignored, never stored as 0 | No (noted) |
| Brand not on the brand list | Kept as written | No (noted) |
| Seller text and manufacturer page disagree | Page value kept, `conflict`, losing value in `<field>_conflict`, level medium | Yes |

### Manufacturer pages

| Situation | What the engine does | What the user sees |
|---|---|---|
| Site blocks the download (401, 403, 429, timeout, refused) | Recorded as `blocked` when the library is built; never worked around (D30) | Product has no page; seller text values only |
| Page gone (404, 410), or a JavaScript shell with fewer than 3 spec words | Recorded as `not-found` | Same |
| Exactly one saved page carries the model name in its title or heading | Exact match: fields extracted from the page | `<field>_source = page` |
| No page carries the name | Seller text only. Embedding search may suggest a "possible match" (similarity 0.70 or more), which never fills fields (D29, D36) | Review, with the suggested page in `review_reason` |
| Two or more pages carry the name | Nothing filled from pages | Review: "ambiguous" |
| The page heading lists several models | Nothing filled from that page | Review: "several models on page" |
| Page too long for the model, or the page call times out | Seller text values kept | Review: "page error" |
| Exact page found, but silent on a field | Seller text value used, level low | Review (low always goes to review) |

### Web pages found by search (Phase 4b)

| Situation | What the engine does | What the user sees |
|---|---|---|
| A search result names none of the product's codes (address, title, snippet) | Not downloaded, except an untitled PDF | Nothing |
| Bot check ("verify you are human") | Counted as a block; the site is skipped for the rest of the run (D72) | Product may have no page |
| Search-results page, review, blog, forum or comparison page (not on the brand's own site) | Rejected (D74) | Same |
| Page head lacks our code, lists several models, has under 5 specs, or copies Icecat | Rejected | Same |
| Page head shows another part code or version of the same family | Held, never used (D69) | Same |
| Our code is 4 characters or fewer and the part code is not on the page | Held; used only as a last resort, every value low (D74) | Review |
| Page from a site other than the brand's | Used; values capped at medium (D64, D70) | More medium values, more sampled for review |
| A page for a whole model family (code shared by several models, D71) | **Not detected**; known risk #36 (1 page of 92 on test, its wrong value went to review) | Possibly a wrong value at medium |

### Confidence and review

Each filled value gets a level (D41): **high** when the exact manufacturer page states it directly; **medium** for a real number from seller text, a page value that disagrees with the seller text, or a port count added up from several lines; **low** for a name or marketing phrase ("Full HD", "up to 4K") or a seller value when the exact page was silent.

A product goes to review (`needs_review = true`) when any of these hold (D43, D44):
- a product error, a `conflict` or a `partial` field
- a page problem: ambiguous, several models, possible match, page error
- any value with level low
- 3 or more rejected fields, or a rejected field plus a medium or low value
- it has a medium value and falls in the 20% medium sample (picked from the product ID, so a rerun picks the same products)
- otherwise, the random 10% of the rest

Values from a page that is not the brand's own are never above medium, and values from a held page are always low, whatever the field's status; brand is never capped (D78). `<field>_reason` says why a check removed or doubted a value.

`review_reason` lists every reason, plus notes that don't flag. Everything else is published as is.

## 4. Constraints: what limits the engine

| Constraint | What it means in practice | Related |
|---|---|---|
| One Mac (M2 Pro, 16 GB RAM) | Models up to about 14B parameters at 4-bit. No GPU server tools such as vLLM (they need an NVIDIA GPU) | |
| One product at a time | About 18 s per product for both tiers (30 minutes per 100). 100,000 products would take about 3 weeks on one Mac | #22 |
| Small local model (Qwen3 4B) | Ignores some instructions ("native resolution", "up to"); Phase 4 measures bigger models | #15 |
| Context window of 8,192 tokens | Long pages fail and go to review; no chunking yet | #12 |
| English assumed, not enforced | Non-English input is processed anyway; one test page was in Chinese | #3 |
| Frozen page library, no live web | Pages are fetched once; new products need a fetch; blocked sites stay without a page | #11 |
| Data terms | Icecat content and manufacturer pages are never committed or shared; only ID and URL lists are. Reproducing needs your own Icecat account | D9 |
| Answer key has errors | 6 of 30 hand-checked dev products had an Icecat error. Measured accuracy has a floor we can't see | #6 |
| 200 products (100 dev, 100 test) | A difference of 2 or 3 wrong values is noise; medium and low can't yet be told apart | #7 |
| Test scored once per phase | Each look wears it out a little; a fresh holdout is needed before Phase 8 | #8 |
| CSV files, no database | No history of a product's values over time; one writer at a time | #21 |
| One category per run | Picked with `ENRICH_CATEGORY`; only monitors exists | #1 |
| No retries, no network pause | Comes in Phase 6 | |
| Cost | Zero: local models only, no paid API | |

## 5. Impact areas: what a change touches

| If you change | Where | What it affects | How to re-measure |
|---|---|---|---|
| A word list, mapping or tolerance (for example "Full HD" to 1920x1080, near miss 0.5) | `enrichment/categories/<name>/settings.toml` | The pipeline's values **and the answer key**, because both go through the same normalizer | Replay dev, rescore (seconds). Check that the key moved the way you meant |
| A field rule or check | `categories/<name>/rules.py`, `enrichment/checks.py` | Statuses (`rejected`), levels, review | Replay, rescore (seconds) |
| Prompt wording | `settings.toml` (`[prompt]` and each field's `prompt`) | Every answer. Bump the prompt version, or resume will refuse | Real model run: about 30 minutes per 100 products |
| The model | `enrichment/llm.py` (`MODEL`) | Every answer, speed | Real run; the exact model ID is recorded per run |
| Confidence rules | `enrichment/confidence.py` | Levels, calibration table, review | Replay, rescore |
| Review numbers (`MEDIUM_SAMPLE_PERCENT`, `REJECTED_LIMIT`, `RANDOM_REVIEW_PERCENT`) | `enrichment/confidence.py`, `enrichment/run.py` | Which products go to review. Never accuracy | Replay |
| Fuzzy threshold (`THRESHOLD`) | `enrichment/fuzzy.py` | Possible-match suggestions only, never values | Page tier rerun (embedding calls only) |
| Page library (URLs, new fetches) | `data/library_urls.csv`, `enrichment/library_fetch.py` | Which products get a page; wrong-product risk | Fetch (network, 2 s per page), then a page tier run with model calls for new pages |
| Answer key corrections | `data/golden/corrections.csv` | Scores only, never the output | Rescore (seconds) |
| Golden set IDs | `data/golden/ids.csv` | Every score and every comparison across phases | Never change mid-phase |
| A field type (number, pair, choice, counts, size3d) | `enrichment/normalize.py` | Every category that uses the type | Replay every category; output must stay identical unless meant to change |
| A new category | New folder under `enrichment/categories/`, plus a golden set builder | Nothing in monitors | Replay monitors: must be identical (D46) |

After the test set has been scored for a phase, any change shows up on test only at the end of the next phase.

## 6. Requirements vs what is built

Requirements from `docs/requirements.md`, where they are built, and which tests cover them.

| Requirement | Built in | Tests | Status |
|---|---|---|---|
| Every value has a quote found in the source (rule 1) | `evidence.py`, `checks.find_source` | `test_extract`, `test_normalize` | Built |
| The value must be readable from its quote | `checks.value_from_quote` | `test_extract`, `test_guards` | Built |
| Not found, zero and not applicable are different (rule 3) | `extract.py` | `test_extract` | **Partly:** nothing ever sets `not_applicable`; no monitor field needs it. Food may (for example, drained weight on a product not packed in liquid) |
| Conflicts: higher-trust source wins and is logged (rule 9) | `page_tier.merge` | `test_page_tier` | Built. Whether the higher-trust source is right more often is not measured (D12, #17) |
| Bad rows are skipped and logged, never a crash | `run.check_rows`, `extract.skipped_row` | `test_extract` | **Partly:** non-English rows are not detected or skipped |
| Never the wrong product's specs | `library.py`, `page_checks.py`, `page_verify.py`, `page_tier.py`, wrong-product check in the scorer | `test_library_search`, `test_page_checks`, `test_4b_fixes`, `break_it.py` | **Partly:** library 0 wrong-product matches on dev and test; 4b pages 1 family page of 92 in use (known risk #36) |
| Hallucination, accuracy and coverage per field | `score.py` | `test_score` | Built |
| Confidence checked against measured accuracy | `confidence.py`, calibration table in `score.py` | `test_confidence`, `test_score` | Built |
| Review rule, plus a random 10% | `confidence.review_by_level`, `run.random_review` | `test_confidence`, `test_extract` | Built |
| Save as you go and resume | `run.py` | `test_extract` | Built |
| Unknown category stops with a clear message | `category.py` | none | Built, not tested |
| A page longer than the model's context is still read | | | **Not built:** the page is sent whole and fails (7 test, 3 dev products lose their page); Phase 6 |
| Pause on a network drop; retries | | | Not built (Phase 6) |
| A simple UI | | | Not built (parked) |

**Gaps found while writing this file:**
1. Non-English text: the requirements say skip and log; the engine processes it. **Decided (D48):** food golden set uses English products only; a cheap language check marks other rows "skipped: not English". To build with the second category (D49).
2. `not_applicable`: defined but never produced. **Decided (D48):** keep it; food fields decide where it applies. To build with the second category (D49).
3. The unknown-category check has no test.
