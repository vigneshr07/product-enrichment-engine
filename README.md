# Product enrichment engine

A product content enrichment engine, rebuilt from scratch on public data as a learning project.

Catalogs are full of products with thin, messy seller data. An enrichment engine fills in the missing specs from the product's own text and from the web, and says how sure it is about each value. This project rebuilds one end to end and uses it to learn evaluation, retrieval, confidence calibration, pipeline hardening and agents on one real problem. It is inspired by a production pipeline for about 100,000 products; that code is not used here.

**The guiding rule: a wrong value is worse than a blank one.** When the engine isn't sure, it leaves the field empty or sends the product to a person.

Learning comes first, speed and polish second. This is not production code.

## What it does
- **In:** a product file (one row per product: id, title, optional brand, model number, barcode, description) and a field list for the category (each field's name, kind and a one-line rule).
- **Out:** for each field, a value with the exact quote it came from and its source, a status, a confidence level (high, medium, low), and per product whether a person should review it, and why.
- **Any category:** each category is a field list, with no category code (D46). Monitors were first because they came with an answer key; Phase 5 added headphones, t-shirts, bookcases, apparel and furniture.

## How it works
1. A small local model (Qwen3 4B via [Ollama](https://ollama.com)) reads the title and returns a value and a quote per field.
2. A web search ([Tavily](https://tavily.com)) finds candidate pages; code keeps the ones that match the product, downloads a few (brand site first; blocked sites are left alone) and picks the best.
3. The model reads that page the same way.
4. Code checks everything: the quote must appear word for word in the source, the value must be readable from the quote, field rules apply.
5. Code counts how many independent sites agree on each value. For fields still open, one call per product to a hosted model (Claude Sonnet 5.6) judges the pages, and code checks each of its claims.
6. A rule in code decides value by value: out with no person, to a person, or blank.

## Key design positions
- **Deterministic pipeline first**; an agent only where the path isn't known in advance, then measured against the pipeline.
- **Confidence is not accuracy:** every confidence level is checked against measured accuracy.
- **Spec-driven and eval-driven:** the answer key and scorer come before the change; test sets are scored once.
- **Keep it simple:** fewest moving parts.

## Results so far

| | Products | Accuracy | Coverage |
|---|---|---|---|
| Phase 1, seller text only (monitors, test) | 100 | 90.9% | 30.5% |
| Phase 2, plus manufacturer pages | 100 | 90.4% | 42.3% |
| Phase 3, plus field rules and confidence levels | 100 | 93.0% | 41.3% |
| Phase 4, model benchmark: four local models tie, the 4B stays | 100 | 93.0% | 41.3% |
| Phase 4b, plus pages found by web search | 100 | 94.4% | 61.9% |
| Phase 5, 45 fresh products in 5 categories | 45 | 85% | 50% |
| Phase 6, an agent version against the pipeline: a tie, the pipeline stays | 25 | | |
| Phase 6b, all search results read; 40 other products | 40 | 87% | 70% |
| **Phase 7, 40 never-seen products in 5 categories** | 40 | **94.8%** | **67%** |

**Where it stands (Phase 7):** 35% of all values go out with no person checking them, 96% of those right (76 of 79). Per category, accuracy / coverage: monitors 97% / 93%, headphones 92% / 89%, apparel 92% / 67%, furniture 92% / 31%, bookcases 100% / 26%.

**Why coverage stops at 67%:** for 11 of the 40 products the tool never got a usable page, and that is 47 of the 72 missing values. The largest single cause is shops that refuse automated downloads, which the tool leaves alone. With a page to read, coverage is 85%. The goal of 90 to 95% in every category is out of reach by reading the open web alone. Full breakdown and what could raise it: [Phase 7 results](docs/phase7-results.md).

Phases 1 to 4b: monitors, coverage = filled fields out of all. From Phase 5: coverage = right values out of those the answer key knows; each row is a different product set, so rows are not a straight before and after. Per category in Phase 5: headphones 100% / 78%, monitors 92% / 62%, apparel 96% / 52%, furniture 45% / 20%, bookshelves 35% / 12%. 

Details: [Phase 1](docs/phase1-baseline.md), [2](docs/phase2-results.md), [3](docs/phase3-results.md), [4](docs/phase4-results.md), [4b](docs/phase4b-results.md), [5](docs/phase5-results.md), [6](docs/phase6-results.md), [6b](docs/phase6b-results.md), [7](docs/phase7-results.md).

## Phases

| Phase | Build | Learn | Status |
|---|---|---|---|
| 0 | Spec, golden set (200 Icecat monitors), scorer | Spec-driven and eval-driven development | done |
| 1 | Extraction from seller text | Baseline: coverage vs accuracy; structured output | done |
| 2 | Manufacturer page library, strict and fuzzy matching | Embeddings, vector search, RAG | done |
| 3 | Confidence levels, calibration, review rule | Confidence vs accuracy | done |
| 4 | Model benchmark | Eval harness, LLM-as-judge, cost and speed | done |
| 4b | Web search for pages, page checks | Search APIs, identity checks | done |
| 5 | Validation on 5 other categories | Does it hold beyond monitors? | done 2026-12-16 |
| 6 | Agent version: a model decides the searches and pages, measured against the pipeline | Agent loop, tool calling, agent vs workflow tradeoffs | done 2026-12-27: a tie |
| 7 | Agreement between sites counted in code, one hosted-model call that judges the pages, a rule that decides what goes out | Abstaining, independent evidence, hosted model cost, test hygiene | done 2026-12-29 |
| 8 | One path from any product file to a filled file, then hardening | Retries, idempotency, bad feeds, monitoring, SQL | next |
| 9 | Upload page, REST API, write-up | Orchestration, model serving | planned |

## Stack
One Mac (Apple M2 Pro, 16 GB). Python 3.13 with [uv](https://docs.astral.sh/uv/); Ollama with `qwen3:4b-instruct-2507-q4_K_M` (extraction) and `nomic-embed-text` (embeddings); numpy for vector search; Tavily free tier for web search; pypdf for spec sheets; CSV files for storage (a database comes in Phase 8); Claude Sonnet 5.6 through the Anthropic API as the judge, about 10 cents a product. No vector database, no headless browser. Built with [Claude Code](https://claude.com/claude-code) as the pair programmer; the core logic is designed in plain English first.

## Docs
| Question | Doc |
|---|---|
| What must the tool do, and how is it measured? | [docs/requirements.md](docs/requirements.md) |
| How does it behave today, and what limits it? | [docs/functional-spec.md](docs/functional-spec.md) |
| What was decided, and why? | [docs/decisions.md](docs/decisions.md) |
| What do we take as true, and what broke? | [docs/assumptions.md](docs/assumptions.md) |
| Where does it stand? | [docs/status.md](docs/status.md) |

## Running it
Needs Python 3.13, uv and Ollama with the two models above.

```bash
uv sync
uv run python -m unittest discover -s tests -q
```

Monitors (golden set): copy `.env.example` to `.env` with your own Open Icecat login, build the golden set (`scripts/build_golden_set.py index`, `fetch`, `build`), then:

```bash
uv run python -m enrichment.run data/golden/dev_input.csv --run-id my-run
uv run python -m enrichment.score data/runs/my-run.csv --split dev
```

Other categories, one command per product set (needs `TAVILY_API_KEY` and `ANTHROPIC_API_KEY` in `.env`; the judge is paid): products in `validation/products_new.csv`, field lists in `validation/categories/` (monitors: `enrichment/categories/`). The first line only shows the steps:

```bash
uv run python validation/run_set.py new my-run --dry
uv run python validation/run_set.py new my-run --max-credits 30 --judge=paid --yes
```

Taking any product file from any place is Phase 8.

## Data and sources
- Product data and the monitor answer key come from the [Open Icecat](https://icecat.biz) catalog, under its own terms. None of its content is committed here.
- Manufacturer and shop pages are used only locally and are not redistributed; only their addresses and check results are committed.
