# Functional spec: how the tool behaves today

**Out of date since Phase 6 (noted 2026-12-29).** It describes the tool after Phase 5. For today's flow and numbers see `docs/phase7-results.md` and "How one product flows" in `docs/phase7-plan.md`; the rewrite belongs to Phase 8.

Short version, rewritten 2026-12-16 after Phase 5. Describes what is built, not what is planned. The long Phase 3 version is in git history at commit `b9291d0`. What the tool must do: `docs/requirements.md`.

## 1. How a run works today
There is **no single command yet** that takes any product file to a filled file: that comes in Phase 7 (D99). Two paths exist:

| Path | Commands | Used for |
|---|---|---|
| Monitors (golden set) | `python -m enrichment.run` (text), `enrichment.page_search` (find pages), `enrichment.page_tier` (read pages), `enrichment.score` | Phases 1 to 4b |
| Any category (Phase 5, test code) | field list in `validation/fields.py`, products in `validation/products.csv`, `validation/round_b.py` per category, `validation/score_fresh.py` | Phase 5 |

`--offline` (Phase 5) and `--answers-from` (monitors) rerun on saved pages and saved model answers: no credits, no new model calls. Every rule change is measured this way.

## 2. Steps for one product (Phase 5 runner)
1. **Read the title** (and description, if any) with the local model (Qwen3 4B).
2. **Search the web** (Tavily, 20 results). If no result is on the brand's own site, find the brand's site and search there too.
3. **Keep results** that show the brand and at least half of the title's distinctive words, or a real model code.
4. **Download** up to 5 pages: brand site first, then spec pages and PDFs, then the rest. A site that blocks us (401, 403, 429, bot check) is skipped, never worked around.
5. **Score each page** on how well its title matches ours (a matching score) and whether it states at least 2 of our fields; a page passes at 0.55. Review, comparison, collection and search-results pages are rejected.
6. If nothing passes, **search again** with the plain title.
7. **Read the best page** (score times source trust: brand 1.0, spec page 0.9, other 0.8); long pages are cut to the part with the most specs (16,384 tokens).
8. **Check every value** (quote, field rules), give it a confidence level, and decide review.

## 3. Review rule
A product goes to a person when it has a conflict, a partial field, a page problem, any low value, 3 or more rejected fields (or one plus a medium value), or falls in the 20% sample of products with a medium value; plus a random 10% of the rest. Values from a page that is not the brand's own are capped at medium.

## 4. Known limits (measured in Phase 5)
| Limit | Effect |
|---|---|
| No usable page for many products | The biggest coverage loss: 11 of 45 fresh products, 7 of 10 bookshelves |
| Brand sites that block bots (Sony 403, Dickies, Skullcandy 429) | Retailer pages instead, or none |
| Brand-site rule is the brand's name (#51) | 6 of 45 brands not recognised (Crate & Barrel, Argos, Beats, Grado, Safco, Alienware) |
| Wrong-product pages | Classified ads, sibling models, collection pages can pass; one sibling page's values went out unseen |
| Sizes read from the title | "76\" bookcase" taken as the width |
| One page per product | Fields the page lacks stay blank; no second source |
| Non-English input; `not_applicable` | Not detected; never produced |
| One product at a time, CSV files, no retries | 10 to 30 s per product; Phase 7 adds a store and retries |

## 5. What a change touches
| Change | Where | Re-measure |
|---|---|---|
| A category's fields, words or units | `validation/fields.py` or `categories/<name>/settings.toml` | Offline rerun (seconds to minutes) |
| A field rule or check | `categories/<name>/rules.py`, `enrichment/checks.py` | Offline rerun |
| Page finding (keep, matching, pass mark) | `enrichment/matching.py`, `validation/round_b.py` | Offline rerun on saved pages; new pages cost credits |
| Prompt or model | `settings.toml`, `enrichment/llm.py` | Real model run |
| Confidence or review numbers | `enrichment/confidence.py` | Offline rerun |
| Phase 5 fixes | `enrichment/fixes.py` (`ENRICH_FIXES=all`) | Offline rerun with and without |
