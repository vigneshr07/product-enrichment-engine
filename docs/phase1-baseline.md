# Phase 1 baseline: extraction from product text alone (2026-12-02)

Phase 1 asked one question: **from a plain seller title and marketing description alone, how much of 8 monitor specs can a small local model fill in, and how often does it get them wrong?** The answer is the baseline every later phase is measured against.

Design: `docs/phase1-extraction-design.md`. Answer key check: `docs/hand-check.md`. Decisions: `docs/decisions.md` (2026-12-01 and 2026-12-02).

## What was built
- **One model call per product** (`enrichment/prompt.py`, `enrichment/llm.py`): Qwen3 4B Instruct via Ollama, temperature 0, the answer forced into a fixed JSON shape (structured output). For each field the model writes a quote first, then the value.
- **Checks in code** (`enrichment/evidence.py`, `enrichment/checks.py`): the quote must appear in the input text, the value must be readable from the quote, and a color must name a color. Anything that fails is removed and marked `rejected`.
- **Normalizer** (`enrichment/normalize.py`): turns written values into one format ("27-inch" to 27.0, "Full HD" to 1920x1080). The answer key goes through the same code, so both sides are compared like for like.
- **Runner** (`enrichment/run.py`): CSV in, CSV out. Each product's row is written as soon as it is done, a stopped run resumes, every run prints a report, and each product gets a review flag with reasons. An Ollama outage stops the run instead of failing every product; a prompt cut off by the context limit is an error, not a quiet answer.
- **Replay** (`--answers-from`): each row keeps the model's raw answer, so a code fix is measured in seconds without calling the model again.
- **Hand-check** of 30 dev products against manufacturer pages, with fixes kept in a corrections file, not silent edits. The scorer (`enrichment/score.py`) was built in Phase 0.

**Final setup:** model `qwen3:4b-instruct-2507-q4_K_M` (ID `0edcdef34593`) via Ollama on an M2 Pro, prompt **p3**, one model call per product, temperature 0.

**Input:** brand + series + model name, the brand's marketing description (empty for about 1 in 5), model number. **Answer key:** Icecat's structured specs, hidden from the pipeline, with corrections from a hand-check.

## Headline numbers

| | Dev (100, tuned on) | **Test (100, scored once)** |
|---|---|---|
| **Hallucination** (wrong / all scored) | 0.9% | **1.2%** |
| **Accuracy** (right / filled in) | 96.0% | **90.4%** |
| **Coverage** (filled in / all scored) | 31.2% | **30.5%** |
| Rejected by checks (caught inventions) | 5.9% | 5.4% |
| Flagged for review | 46 | 48 |
| Errors | 0 | 0 |
| Model time per product | 6.9 s | 6.9 s |

Overall figures are the average of the 8 field rows (each field counts equally).

**Reading it:** the pipeline fills in about 3 in 10 values and gets about 9 in 10 of those right. Accuracy dropped 6 points from dev to test: dev was tuned on (code fixes and prompts came from its errors), so it is optimistic. Coverage and hallucination held steady, so the pipeline generalizes. The test answer key was not hand-checked (only dev was), so some test "wrong" values are likely key errors; see below.

**Did it meet the goal?** VR's success criterion, set before the first run: low hallucination matters most; low coverage is expected from text-only input ("2% hallucination with 30% coverage is a success"). Result: 1.2% and 30.5%. Yes.

## By field (test set)

| Field | Halluc. | Accuracy | Coverage | Rejected | Notes |
|---|---|---|---|---|---|
| brand | 0.0% | 100% | 100% | 0% | Copied from the input by code |
| screen size | 3.0% | 90.6% | 32.0% | 2.0% | All 3 wrong are marketing rounding (22 for 21.5) |
| refresh rate | 0.0% | 100% | 28.3% | 2.2% | |
| resolution | 2.0% | 94.6% | 37.0% | 3.0% | "Up to 4K" family text, "Ultrawide 4K" |
| color | 3.1% | **62.5%** | 8.2% | 6.2% | Weakest accuracy; definition issues |
| panel type | 1.3% | 96.3% | 35.5% | 0% | 1 code gap ("In-Plane-Switching") |
| ports | 0.4% | 88.9% | **3.2%** | **29.9%** | Text rarely states counts; model guesses counts |
| dimensions | 0.0% | n/a | **0%** | 0% | Marketing text never states size without stand |

## Why values are wrong (10 wrong on test, 7 on dev)

Sorted by whose fault, the method from the dev error analysis:

| Cause | Test | Dev | Fix |
|---|---|---|---|
| **Text**: rounding (22" for 21.5"), text for another variant ("up to 4K"), text vs Icecat disagreement | 6 | 5 | No prompt can fix. Phase 2 outside sources. |
| **Definition**: first-color rule ("white and silver" gives white, Icecat says silver), "Ultrawide 4K" mapped to 3840x2160, DP Out | 2 | 1 | Decisions for VR |
| **Model**: ignores "native resolution" (dual-mode AOC), ignores "up to" | 1 | 2 | Bigger model (Phase 4) |
| **Code gap**: "In-Plane-Switching" with hyphens not recognized | 1 | 0 | Small normalizer fix, made after Phase 1 (fixing it now would be tuning on test) |

**Only about 1 in 5 wrong values is the model's fault.** Most are the text or the definitions.

**Hidden mistakes:** 2 of the 10 test wrong values were on products with no review flag (a "two HDMI" quote where Icecat says 1, and "17\"" read as 16.9 from "43cm"). That's what the random 10% review sample is for: the checks can't see a wrong value with a real quote.

## The answer key is wrong more often than the model

A hand-check of 30 dev products against manufacturer pages (`docs/hand-check.md`) found **confirmed Icecat errors in 6 of 30 products (20%)**, plus 3 doubtful. VR's check of the Dell S2719DGF adds one more. Errors cluster in ports and dimensions: mixed units, with-stand sizes labeled without-stand, version numbers stored as port counts. After corrections, dev hallucination dropped from 1.1% to 0.9%: two "model mistakes" were right all along.

Compare: the model's own error rate is about 1%. **Scores are only as good as the answer key**, so the remaining 70 hand-checks matter before Phase 7.

## What worked
- **Code checks catch inventions.** The evidence check (quote must be in the text), the value check (quote must say the value) and the color-word check rejected 5 to 9% of all values. Without them, those values would have gone out as filled-in answers, and most were inventions (for example, invented port counts of 0).
- **Quote first, then value**, plus structured output: no answer-shape errors in any of the 500 product calls across the full runs.
- **Measure one change at a time.** Code fixes were measured by replaying saved answers (seconds); prompt changes by real runs (13 minutes). The color check alone took color hallucination from 3.1% to 0%.
- **Breaking it on purpose found two silent failures:** a cut-off context gave plausible but worse answers with no error (now a loud error), and an Ollama outage marked 76 products as failed (now the run stops and resumes).

## What didn't
- **Prompt wording has limits.** p2 to p3 changed none of the wrong values; the 4B model still picked 320 Hz over "native" 160 Hz.
- **Ports:** the model names ports but guesses counts. Coverage 3%, and about a third of products have a rejected port entry.
- **Dimensions:** 0% coverage. The marketing text simply doesn't contain them.
- **Model-code decoding** (Dell S2719 = 27") was tried and dropped: it gives the marketed size, it is inferring, and per-brand rule tables don't scale.

## What Phase 2 should fix
1. **Outside sources (RAG):** the only way to get dimensions, port counts and true sizes (23.8 vs "24"). Expect the biggest coverage gain in ports and dimensions.
2. **Conflicts become real:** text vs outside source. The conflict status and trust order get their first real use.
3. **Network pause and retry** for hosted models and web pages.

## Phase 4 list (from this phase)
- 4B vs 8B, Instruct vs Thinking, Q4 vs Q8: does a bigger model follow "native resolution" and "count only if written"?
- One call vs seven calls (moved from Phase 1).
- Statistical noise: with about 9 wrong values per 100 products, differences of 2 or 3 are within noise. Use a larger golden set.

## Open items carried forward
- Hand-check the other 70 products (and some test products) before trusting Phase 7 numbers.
- Normalizer gap: "In-Plane-Switching" (hyphens). Fixed 2026-12-06; replayed test: hallucination 1.2% to 1.1%, accuracy 90.4% to 90.9% (fix found on test, so not a fresh score; the baseline above stays as measured).
- Definition calls for VR: multi-color products (first color wins vs Icecat's main color); "Ultrawide 4K" marketing names.
- Estimate the coverage ceiling: how many fields does the text actually state?

## Runs
All outputs are local in `data/runs/` (gitignored): `dev-p1-a` to `dev-p1-e`, `dev-p2-a`, `dev-p3-a` (final dev), `test-p3-a` (final test). Each row stores the model's raw answer, so later code fixes can be replayed without the model.
