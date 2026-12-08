# Enrichment rebuild

A learning project: a product content enrichment pipeline for computer monitors, rebuilt from scratch on public data.

It reads a plain seller-style product title and description, fills 8 spec fields, and checks every value before keeping it. The guiding rule: **a wrong value is worse than a blank one.** When the pipeline isn't sure, it leaves the field empty or sends the product to a person.

This is not production code. It is a place to learn evaluation, retrieval, confidence calibration and pipeline hardening on one real problem, one phase at a time.

## What it does

**Input:** one CSV row per product (`product_id`, `name`, `description`, `model_number`, `gtin`, `brand`).

**Output:** for each of 8 fields (brand, screen size, refresh rate, resolution, color, panel type, ports, dimensions):
- the normalized value
- the exact quote it came from, and where (seller text or manufacturer page)
- a status (`found`, `not_found`, `rejected`, `conflict`, `partial`)
- a confidence level (`high`, `medium`, `low`)
- per product, whether it needs human review, and why

## How it works

1. **Extract from the seller text.** A small local model (Qwen3 4B via [Ollama](https://ollama.com)) returns a value and a quote for each field.
2. **Check everything in code.** The quote must appear word for word in the source. The value must be readable from the quote. Field rules apply (for example, dimensions must be the without-stand size, and a resolution must fit a stated aspect ratio). Anything that fails is removed and marked `rejected`.
3. **Find the manufacturer page.** A saved local library of manufacturer pages and spec sheets is searched by exact model name (suffix included). If that finds nothing, an embedding search (`nomic-embed-text`, plain numpy) suggests a possible page for a reviewer, and never fills fields.
4. **Extract from the page** with the same checks. The page beats the seller text; a disagreement is recorded as a `conflict`.
5. **Give each value a confidence level** from things code can verify: page vs seller text, a number vs a marketing name ("Full HD", "up to 4K"), a conflict, a port count added up from several lines.
6. **Decide review.** Low values always go to a person, medium values are sampled, high values are published, plus a random 10% check.

## How it is measured

- **Golden set:** 200 monitors from the [Open Icecat](https://icecat.biz) catalog. Icecat's structured spec fields are hidden and used as the answer key; the pipeline only sees seller-like text. Split into dev (looked at while building) and test (scored once at the end of each phase).
- **Metrics per field:** hallucination rate (wrong values out of all fields: the headline number), accuracy (right out of filled), coverage (filled out of all).
- **Calibration:** for each confidence level, how often its values are actually right, with a 95% range.

## Results so far

| | Coverage | Hallucination | Accuracy |
|---|---|---|---|
| Phase 1, seller text only (test) | 30.5% | 1.1% | 90.9% |
| Phase 2, plus manufacturer pages (test) | 42.3% | 2.0% | 90.4% |

Wrong-product page matches: 0 on dev and 0 on test.

Phase 3 confidence levels on dev (test not scored yet):

| Level | Accuracy | 95% range |
|---|---|---|
| high | 99.7% | 98% to 100% |
| medium | 94.5% | 87% to 98% |
| low | 83.3% | 64% to 93% |

Details: [Phase 1 baseline](docs/phase1-baseline.md), [Phase 2 results](docs/phase2-results.md), [current status](docs/status.md).

## Phases

| Phase | Build | Status |
|---|---|---|
| 0 | Spec, dataset, golden set, scorer | done |
| 1 | Extraction from seller text with a local model | done |
| 2 | Manufacturer page library: strict match, then embedding match | done |
| 3 | Confidence levels, calibration, review rule | in progress |
| 4 | Model benchmark, eval harness, LLM-as-judge | planned |
| 5 | Hardening: retries, idempotency, bad feeds, monitoring | planned |
| 6 | Orchestration, REST API, guardrails | planned |
| 7 | Agent version vs pipeline, write-up | planned |

## Repository layout

```
enrichment/   the pipeline: extraction, checks, page library, confidence, scorer
scripts/      golden set builder (Open Icecat)
tests/        unit tests
toys/         small learning versions (embedding search in plain numpy)
docs/         spec, design decisions, phase results, status
data/         only ID lists and URL lists are committed (see below)
```

Good places to start reading: [docs/spec.md](docs/spec.md) (what the pipeline must do) and [docs/decisions.md](docs/decisions.md) (every design choice, the options and why).

## Running it

Needs Python 3.13, [uv](https://docs.astral.sh/uv/) and Ollama with the two models:

```bash
ollama pull qwen3:4b-instruct-2507-q4_K_M
ollama pull nomic-embed-text
uv sync
uv run python -m unittest -q
```

**Data is not in the repo.** Icecat text and manufacturer pages stay local, so you build your own copy:
1. Copy `.env.example` to `.env` and add your own Open Icecat login.
2. Build the golden set: `uv run python scripts/build_golden_set.py index`, then `fetch`, then `build`.
3. Run and score:

```bash
uv run python -m enrichment.run data/golden/dev_input.csv --run-id my-run
uv run python -m enrichment.score data/runs/my-run.csv --split dev
```

The manufacturer page library (`enrichment/library_fetch.py`, URLs in `data/library_urls.csv`) downloads each page once, slowly, with an honest client name, and treats blocked pages as not found.

## Data and sources

- Product data and the answer key come from the Open Icecat catalog, under its own terms. None of its content is committed here.
- Manufacturer pages are used only as a local reference library and are not redistributed.
