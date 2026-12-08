# Product enrichment engine

A product content enrichment engine, rebuilt from scratch on public data as a learning project.

Catalogs are full of products with thin, messy seller data. An enrichment engine fills in the missing specs (size, resolution, ports, dimensions and so on) from the product's own text and from trusted outside sources, and says how sure it is about each value. This project rebuilds one, end to end, and uses it to learn evaluation, retrieval, confidence calibration, pipeline hardening and agents on one real problem instead of studying them separately.

It is inspired by a production pipeline for a catalog of about 100,000 products. That code is not used or available here; everything is written from scratch.

**The guiding rule: a wrong value is worse than a blank one.** When the engine isn't sure, it leaves the field empty or sends the product to a person.

Learning comes first, speed and polish second. This is not production code.

## General engine, one category at a time

The method is meant to work for any product category. The first category is **computer monitors**, with 8 fields, because a narrow scope makes every result measurable.

What carries over to any category:
- evidence checks: every value needs a quote that appears word for word in the source
- source trust order and conflict handling (manufacturer page beats seller text)
- exact model matching against a reference library, with fuzzy matching for review only
- confidence levels, calibration against measured accuracy, and the review rule
- the golden set method and the scorer

What is specific to each category lives in its own folder, `enrichment/categories/<name>/`:
- `settings.toml`: the fields and their types (number with unit, pair, choice from a list, counts per type, 3D size), the words that map text to values (for example "Full HD" to 1920x1080), the prompt wording and the scoring tolerances
- `rules.py`: checks that can't be written as settings (for monitors: dimensions without stand, resolution vs aspect ratio, ports by type)

Pick the category with `ENRICH_CATEGORY` (default `monitors`). Adding a category means writing those two files, plus a golden set to measure it. Honest status: only monitors exist today; packaged food (Open Food Facts) is next, to prove the design on a very different category.

## Key design positions

- **Deterministic pipeline first.** Fixed steps decided in code. An agent is added only where the path isn't known in advance (no barcode, an ambiguous title, conflicting sources).
- **Then an agent version**, run on the same golden set as the pipeline. Compare accuracy, cost per product and speed. Measure the answer, don't assume it.
- **Confidence is not accuracy.** Every confidence level is checked against measured accuracy on the golden set.
- **Spec-driven and eval-driven.** The spec and the scorer came before the pipeline. Every change is measured on a dev set; the test set is scored once, at the end of each phase.
- **Keep it simple.** Fewest moving parts that do the job; one tool per category.

## What it does

**Input:** one CSV row per product (`product_id`, `name`, `description`, `model_number`, `gtin`, `brand`).

**Output:** for each field (for monitors: brand, screen size, refresh rate, resolution, color, panel type, ports, dimensions):
- the normalized value
- the exact quote it came from, and where (seller text or manufacturer page)
- a status (`found`, `not_found`, `rejected`, `conflict`, `partial`)
- a confidence level (`high`, `medium`, `low`)
- per product, whether it needs human review, and why

## How it works

1. **Extract from the seller text.** A small local model (Qwen3 4B via [Ollama](https://ollama.com)) returns a value and a quote for each field.
2. **Check everything in code.** The quote must appear word for word in the source. The value must be readable from the quote. Field rules apply (for example, dimensions must be the without-stand size, a resolution must fit a stated aspect ratio, a refresh rate quote must not name another resolution). Anything that fails is removed and marked `rejected`.
3. **Find the manufacturer page.** A saved local library of manufacturer pages and spec sheets is searched by exact model name (suffix included). If that finds nothing, an embedding search (`nomic-embed-text`, plain numpy) suggests a possible page for a reviewer, and never fills fields.
4. **Extract from the page** with the same checks. The page beats the seller text; a disagreement is recorded as a `conflict`.
5. **Give each value a confidence level** from things code can verify: page vs seller text, a number vs a marketing name ("Full HD", "up to 4K"), a conflict, a port count added up from several lines.
6. **Decide review.** Low values always go to a person, medium values are sampled, high values are published, plus a random 10% check.

## How it is measured

- **Golden set:** 200 monitors from the [Open Icecat](https://icecat.biz) catalog. Icecat's structured spec fields are hidden and used as the answer key; the engine only sees seller-like text. Split into dev (looked at while building) and test (scored once per phase).
- **Metrics per field:** hallucination rate (wrong values out of all fields: the headline number), accuracy (right out of filled), coverage (filled out of all).
- **Calibration:** for each confidence level, how often its values are actually right, with a 95% range.
- **Break-it tests:** each working piece is attacked on purpose (a removed page, a sibling model's spec row pasted into a page) to see the failure before fixing it.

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

Each phase ends with something finished and working, and meets its done criteria before the next starts.

| Phase | Build | Learn | Status |
|---|---|---|---|
| 0 | Spec, scope, dataset, golden set, scorer | Spec-driven and eval-driven development; golden sets | done |
| 1 | Extraction from seller text with a local model | Baseline: coverage vs accuracy; tokens, temperature, structured output | done |
| 2 | Manufacturer page library: strict model match, then embedding match | Strict vs fuzzy matching; embeddings, vector search, RAG | done |
| 3 | Confidence levels, calibration, review rule | Confidence vs accuracy, calibration, review thresholds | in progress |
| 4 | Model benchmark on the golden set | Eval harness, LLM-as-judge, cost and speed per product | planned |
| 5 | Hardening | Retries, idempotency, conflicting updates, bad supplier feeds, monitoring, reconciliation | planned |
| 6 | Orchestration, REST API with keys, rate limits, guardrails, token metering | One agent framework, agent patterns, model serving | planned |
| 7 | Agent version vs pipeline, public results page, write-up | Experiment design, agent vs workflow tradeoffs | planned |

## Models

The engine's own models (separate from the coding assistant that builds it):
- **Now:** Qwen3 4B (instruct) via Ollama, local and free; `nomic-embed-text` for embeddings.
- **Phase 4 benchmark:** a larger local model of the same family (about 8B) to see what size buys, a hosted free tier, and optionally a small paid Claude model, all on the same golden set.

## How it is built

The design of the core logic (matching rules, confidence levels, review rule, retries) is written in plain English first, then turned into code with [Claude Code](https://claude.com/claude-code) as the pair programmer. Every design choice, the options considered and why, is in [docs/decisions.md](docs/decisions.md).

## Repository layout

```
enrichment/   the engine: extraction, checks, page library, confidence, scorer
scripts/      golden set builder (Open Icecat)
tests/        unit tests
toys/         small learning versions (embedding search in plain numpy)
docs/         spec, design decisions, phase results, status
data/         only ID lists and URL lists are committed (see below)
```

Good places to start reading: [docs/spec.md](docs/spec.md) (what the engine must do), [docs/decisions.md](docs/decisions.md) (every design choice) and [docs/assumptions.md](docs/assumptions.md) (what the project takes as true, and which assumptions broke).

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
