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
- page search on the web with identity checks (the page must name our model; sibling, family, review and bot-check pages are not used)
- confidence levels, calibration against measured accuracy, and the review rule
- the golden set method and the scorer

What is specific to each category lives in its own folder, `enrichment/categories/<name>/`:
- `settings.toml`: the fields and their types (number with unit, pair, choice from a list, counts per type, 3D size), the words that map text to values (for example "Full HD" to 1920x1080), the prompt wording and the scoring tolerances
- `rules.py`: checks that can't be written as settings (for monitors: dimensions without stand, resolution vs aspect ratio, ports by type)

Pick the category with `ENRICH_CATEGORY` (default `monitors`). Adding a category means writing those two files, plus a golden set to measure it. Honest status: only monitors exist today; the web page steps run only on the golden set products, not on any input file. Phase 5 tests three other categories with 30 real products (D79).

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
3. **Find a page for the product.** First a saved local library of manufacturer pages and spec sheets, searched by exact model name (suffix included); an embedding search (`nomic-embed-text`, plain numpy) may suggest a possible page for a reviewer, and never fills fields. If the library has nothing, a page found by web search ([Tavily](https://tavily.com)): the brand's own sites first, then shops and spec databases. Every downloaded page must name our model in its title or heading and pass checks for sibling models, several models, too few specs, bot checks, reviews and blogs, and copies of the answer key.
4. **Extract from the page** with the same checks. The page beats the seller text; a disagreement is recorded as a `conflict`. Values from a site other than the brand's own are capped at medium confidence.
5. **Give each value a confidence level** from things code can verify: page vs seller text, a number vs a marketing name ("Full HD", "up to 4K"), a conflict, a port count added up from several lines.
6. **Decide review.** Low values always go to a person, medium values are sampled, high values are published, plus a random 10% check.

## How it is measured

- **Golden set:** 200 monitors from the [Open Icecat](https://icecat.biz) catalog. Icecat's structured spec fields are hidden and used as the answer key; the engine only sees seller-like text. Split into dev (looked at while building) and test (scored once per phase).
- **Metrics per field:** hallucination rate (wrong values out of all fields: the headline number), accuracy (right out of filled), coverage (filled out of all).
- **Calibration:** for each confidence level, how often its values are actually right, with a 95% range.
- **Break-it tests:** each working piece is attacked on purpose (a removed page, a sibling model's spec row pasted into a page) to see the failure before fixing it.

## Results so far

All on the test set, scored once per phase.

| | Coverage | Hallucination | Accuracy |
|---|---|---|---|
| Phase 1, seller text only | 30.5% | 1.1% | 90.9% |
| Phase 2, plus manufacturer pages | 42.3% | 2.0% | 90.4% |
| Phase 3, plus field rules and confidence levels | 41.3% | 1.2% | 93.0% |
| Phase 4, model benchmark: four local models tie, the 4B stays | 41.3% | 1.2% | 93.0% |
| Phase 4b, plus pages found by web search | 61.9% | 2.3% | 94.4% |

These averages include brand, which is copied from the input and always right. Without it, Phase 4b on test is 93.6% accuracy and 56.4% coverage; that is the headline from now on (D78).

The 4b row uses the scorer as of 4b (0-count ports no longer scored, D75); Phase 4 re-scored the same way: 41.4% coverage, 93.0% accuracy. Products with a page went from 34 to 86 of 100 on test. Wrong-product pages: 0 from the library on dev and test; 1 of the 92 web pages in use covers a whole model family (its wrong value went to review).

Confidence levels after Phase 4b (how often each level's values are actually right):

| Level | Dev accuracy | Test accuracy | Test 95% range |
|---|---|---|---|
| high | 99.4% | 97.5% | 95% to 99% |
| medium | 96.0% | 93.8% | 89% to 97% |
| low | 88.9% | 88.1% | 75% to 95% |

These are as scored at the end of Phase 4b, with brand, before the confidence cap fix (D78). Without brand, high is 96.7% on test.

With the review rule, 79 of 100 test products go to a person (63 before 4b: more values now come from shop pages, capped at medium and sampled).

Details: [Phase 1 baseline](docs/phase1-baseline.md), [Phase 2](docs/phase2-results.md), [Phase 3](docs/phase3-results.md), [Phase 4](docs/phase4-results.md), [Phase 4b](docs/phase4b-results.md), [current status](docs/status.md).

## Phases

Each phase ends with something finished and working, and meets its done criteria before the next starts.

| Phase | Build | Learn | Status |
|---|---|---|---|
| 0 | Spec, scope, dataset, golden set, scorer | Spec-driven and eval-driven development; golden sets | done |
| 1 | Extraction from seller text with a local model | Baseline: coverage vs accuracy; tokens, temperature, structured output | done |
| 2 | Manufacturer page library: strict model match, then embedding match | Strict vs fuzzy matching; embeddings, vector search, RAG | done |
| 3 | Confidence levels, calibration, review rule | Confidence vs accuracy, calibration, review thresholds | done |
| 4 | Model benchmark on the golden set | Eval harness, LLM-as-judge, cost and speed per product | done |
| 4b | Page coverage: web search, page checks | Search APIs, identity checks, staged downloads within site rules | done |
| 5 | Validation: 30 real products in 3 other categories | Does the work so far hold beyond monitors, and can it become a useful tool? | next |
| 6 | One path from any product file to a filled file, then hardening | Retries, idempotency, conflicting updates, bad supplier feeds, monitoring, reconciliation | planned, depends on 5 |
| 7 | Upload page, orchestration, REST API with keys, rate limits, guardrails, token metering | One agent framework, agent patterns, model serving | planned |
| 8 | Agent version vs pipeline, pilot, public results page, write-up | Experiment design, agent vs workflow tradeoffs | planned |

## Stack

Everything runs on one Mac (Apple M2 Pro, 16 GB RAM). The only outside service is a web search API on its free tier; no paid APIs.

| Part | What is used | Why |
|---|---|---|
| Language | Python 3.13, managed with [uv](https://docs.astral.sh/uv/) | uv installs Python and the packages and keeps them per project |
| Model server | [Ollama](https://ollama.com), local | Runs open models on the Mac's GPU and serves them to code over a local web address |
| Extraction model | Qwen3 4B Instruct, 4-bit (`qwen3:4b-instruct-2507-q4_K_M`) | Small, fast, good at following a fixed answer format; tied with Qwen3 8B, Qwen3 4B Thinking and Gemma 3 12B in Phase 4, and the fastest |
| Embedding model | `nomic-embed-text` via Ollama | Turns titles and page heads into vectors for the fuzzy page search |
| Vector search | numpy | 200 products need no vector database |
| Web search | [Tavily](https://tavily.com), free tier (1,000 searches a month) | Two searches per product find candidate pages, plus a looser search for products still without one: 2 to 4 credits per product |
| PDF reading | pypdf | Manufacturer spec sheets are often PDFs |
| Everything else | Python's standard library | Web requests, CSV, settings files (TOML), tests (unittest) |
| Storage | CSV files | Enough at this size; a database comes with hardening (Phase 6) |
| Data | [Open Icecat](https://icecat.biz) catalog, manufacturer and shop pages | Icecat is the answer key; web pages are the outside source |
| Build tools | git, GitHub, Homebrew, [Claude Code](https://claude.com/claude-code) | Claude Code is the pair programmer, separate from the engine's own models |

**Tried in Phase 4:** Qwen3 8B, Qwen3 4B Thinking and Gemma 3 12B on the same golden set, Promptfoo as an eval tool, and Gemma 3 12B as an LLM judge. **Planned, not used yet:** Phase 6 adds SQLite. Phase 7 adds one agent framework (LangGraph or the Claude Agent SDK), 8-bit precision and a hosted model.

**Left out on purpose:** no vector database, no headless browser to get past blocked sites, no agent framework yet. Fewest moving parts first.

## How it is built

The design of the core logic (matching rules, confidence levels, review rule, retries) is written in plain English first, then turned into code with [Claude Code](https://claude.com/claude-code) as the pair programmer. Every design choice, the options considered and why, is in [docs/decisions.md](docs/decisions.md).

## Repository layout

```
enrichment/   the engine: extraction, checks, page library, web page search and checks, confidence, scorer
scripts/      golden set builder (Open Icecat)
tests/        unit tests
toys/         small learning versions (embedding search in plain numpy, calibration, Promptfoo)
docs/         requirements, functional spec, decisions, assumptions, phase results, status
data/         only ID lists and URL lists are committed (see below)
```

## Docs: which one answers what

| Question | Doc |
|---|---|
| What must the engine produce, and how is it scored? | [docs/requirements.md](docs/requirements.md) |
| How does it behave in each situation, what limits it, what does a change touch? | [docs/functional-spec.md](docs/functional-spec.md) |
| What was decided, what kind of decision, and what it did to the results? | [docs/decisions.md](docs/decisions.md) (index at the top) |
| What do we take as true without proof, and which assumptions broke? | [docs/assumptions.md](docs/assumptions.md) |
| What did each phase find? | [Phase 1](docs/phase1-baseline.md), [Phase 2](docs/phase2-results.md), [Phase 3](docs/phase3-results.md), [Phase 4](docs/phase4-results.md), [Phase 4b](docs/phase4b-results.md) |
| Where does the project stand now, and what is carried into the next phase? | [docs/status.md](docs/status.md) |
| What is the very next step? | [docs/now.md](docs/now.md) |
| How was Phase 1 designed, step by step? (history) | [docs/phase1-extraction-design.md](docs/phase1-extraction-design.md) |

## Running it

Needs Python 3.13, [uv](https://docs.astral.sh/uv/) and Ollama with the two models:

```bash
ollama pull qwen3:4b-instruct-2507-q4_K_M
ollama pull nomic-embed-text
uv sync
uv run python -m unittest discover -s tests -q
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

Pages from web search (Phase 4b) need a Tavily key (`TAVILY_API_KEY` in `.env`): `enrichment.page_search` finds candidate addresses, `enrichment.page_verify --staged` downloads and checks them, and `enrichment.page_tier --lookup library --with-4b` uses them. Blocked sites and bot checks are never worked around.

## Data and sources

- Product data and the answer key come from the Open Icecat catalog, under its own terms. None of its content is committed here.
- Manufacturer and shop pages are used only as a local reference library and are not redistributed; only their addresses and check results are committed.
