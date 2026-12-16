# Decisions

Every design decision: the options, what was picked, why, and what it did to the results. Read the index first; each ID links to the full entry below (newest first).

**Type:** Scope (what is in or out), Data (dataset, golden set, answer key), Measurement (scoring, done criteria), Field rules (field definitions and value checks), Matching and search (finding the product's own page), Architecture (pipeline steps, failure handling, code structure), Model (model and prompt), Review (confidence levels, who looks at what), Tools, repo and docs.

**Impact:** High = changes the design or a headline number, or is costly to undo. Medium = changes one part, or one or two fields measurably. Low = a detail, or easy to swap.

**Status:** In force, Changed by (a later decision changed part of it), Replaced by, Withdrawn, Open, Done.

**New entries:** heading `## D<next number>. <date>: <decision>`, then problem, options, picked, why, result. Add a row to the index.

## Index

### Phase 5: validation (2026-12-15 onward)

| ID | Date | Decision | Type | Impact | Status | Result |
|---|---|---|---|---|---|---|
| [D96](#d96-2026-12-16-fresh-rerun-results-and-an-offline-flaw-fixed-claude) | 2026-12-16 | Fresh rerun of 45 products scored (85% accuracy, 50% coverage, 6 wrong out unseen); offline runs now skip blocked sites before "not saved", which changes the D92 offline numbers (97%/67% to 96%/69%, 2 wrong out unseen) | Measurement | High | Done | No category reaches 95% coverage; Phase 5 completion is VR's call |
| [D95](#d95-2026-12-16-vrs-75-product-answer-key-converted-to-the-tools-values-vr) | 2026-12-16 | VR's 75-product key (no template needed) converted to the tool's values by the field rules; VR's picks for 3 cells (A3 fit relaxed, A6 fit slim, F1 depth 71.88); monitor sizes without stand from VR's notes | Data | Medium | In force | 245 fresh values, 7 unknown, 76 converted, all valid tool values |
| [D94](#d94-2026-12-16-field-lists-for-apparel-and-furniture-vr) | 2026-12-16 | Apparel: material, material_percent, fit, closure, care. Furniture: frame_material, width, height (highest if adjustable), depth, weight (kg). Every field applies to every product; no type word in searches | Field rules | Medium | In force | 24 sample sentences read right; not run on pages |
| [D93](#d93-2026-12-16-the-4b-stays-for-reading-pages-8b-and-gemma-12b-tested-again-vr) | 2026-12-16 | Qwen 4B stays the page reader: on the 40 Phase 5 products with all fixes, 8B and Gemma 12B are less accurate, fill less and are 2 to 4 times slower | Model | Low | In force | 97% / 67% vs 96% / 63% and 94% / 63% |
| [D92](#d92-2026-12-16-build-all-phase-5-fixes-behind-switches-one-fresh-rerun-vr) | 2026-12-16 | Build the 16 fixes from the Round B findings, each behind an on/off switch (`enrichment/fixes.py`); check them on saved pages and cached model answers (no credits); then one rerun on 20 to 30 fresh products plus the old 30 and 10 test monitors | Process | Medium | In force | Being built |
| [D91](#d91-2026-12-16-coverage-target-95-in-every-category-acceptance-is-a-human-call-vr) | 2026-12-16 | Coverage target is 95% in every category, electronics and apparel alike; what is acceptable below that is a human decision after enrichment, not a hard rule in the tool | Scope | Medium | In force | Round B: 57% overall |
| [D90](#d90-2026-12-16-round-b-scope-blocking-and-a-matching-score-vr) | 2026-12-16 | Round B: brand and identity-word blocking, a matching score per page (two-way word overlap, codes with endings, exact brand site), useful page = 2 of our fields, choose by score x trust, weak match capped at medium, long pages cut, pick-largest setting; pass mark set on ~100 dev-monitor pages labeled by Claude | Matching and search | High | In force | Being built |
| [D89](#d89-2026-12-16-the-30-products-get-full-seller-titles-vr) | 2026-12-16 | The 30 new products get full seller-style titles (what a catalog team actually receives); Round A results on short titles kept as the baseline; the 30 rerun after the filter redesign | Data | Medium | In force | Titles in `validation/products.csv` |
| [D88](#d88-2026-12-16-no-predictions-in-phase-5-run-all-40-then-tune-vr) | 2026-12-16 | No predictions in Phase 5 (rule 3 paused); run Round A on all 40 now; then tune what fails (on the 30 new products only, never on the 10 test monitors); Claude checks its own grading against the monitors' answer key | Process, measurement | Medium | In force | Run started 2026-12-16 |
| [D87](#d87-2026-12-16-claude-grades-the-phase-5-values-not-vr-vr) | 2026-12-16 | VR does no hand checking in Phase 5; Claude grades the 30 non-monitor products against the saved pages; the 10 monitors are scored against the answer key | Measurement | High | In force | How far Claude's grades can be trusted: assumption #48 |
| [D86](#d86-2026-12-16-10-golden-test-monitors-as-a-control-vr) | 2026-12-16 | 10 golden test monitors added to Phase 5 as a control (40 products, 4 categories), drawn from the 52 that 4b found by web search | Measurement | Medium | In force | Runner change for monitors not built yet |
| [D85](#d85-2026-12-16-download-order-kept-decided-after-round-a-vr) | 2026-12-16 | Download order kept (brand site, spec pages and PDFs, the rest); big retailers second is decided after Round A | Web search | Low | In force (Phase 5 runner) | Waits on Round A |
| [D84](#d84-2026-12-16-local-commits-allowed-again-github-still-paused-vr) | 2026-12-16 | Local commits are fine again; no push to GitHub until Phase 5 is complete unless VR says yes (maybe a branch then) | Process | Low | In force | 6 local commits so far |
| [D83](#d83-2026-12-16-download-cap-3-vs-20-measured-in-one-run-vr) | 2026-12-16 | Round A downloads as run in 4b (3 other pages, then up to 20) and logs where the page came, so one run shows cap 3 vs cap 20 | Web search | Medium | In force (Phase 5 runner) | H1: position 1, within 3 |
| [D82](#d82-2026-12-16-search-20-results-brand-site-first-no-brand-list-vr) | 2026-12-16 | Search asks for 20 results (same 1 credit); the brand's own site is found by its name in the address, no typed brand list; download order brand site, spec pages and PDFs, then the rest | Web search | High | In force (Phase 5 runner) | H1: Sony's pages ranked first, all 403 (blocked, D30); a spec site used |
| [D81](#d81-2026-12-15-what-happens-with-each-review-finding) | 2026-12-15 | Where each finding of the Phase 0 to 4b review goes: fixed, tested in Phase 5, later, or open | Scope | Medium | In force | 20 findings, each with a home. |
| [D80](#d80-2026-12-15-who-the-tool-is-for-and-how-big-vr) | 2026-12-15 | The tool is for non-technical catalog teams, any category, at most about 100,000 products in total, in batches; under 1,000 per batch for now; a paid search plan comes later | Scope | High | In force | Very large scale is out of scope. |
| [D79](#d79-2026-12-15-phase-5-is-a-validation-phase-vr) | 2026-12-15 | Phase 5 validates whether the work of Phases 0 to 4b is useful beyond monitors and whether a useful tool is possible: 30 real products, 3 categories. Hardening and later phases move by one | Scope | High | In force | Plan: `docs/phase5-plan.md`. |

### Phase 4 (2026-12-13 onward)

| ID | Date | Decision | Type | Impact | Status | Result |
|---|---|---|---|---|---|---|
| [D78](#d78-2026-12-15-fixes-from-the-phase-0-to-4b-review-claude-vr-said-go) | 2026-12-15 | Review fixes: confidence caps follow the value, not the status; brand never capped; a reason column per field; headline scores leave brand out | Review, measurement | Medium | In force | 240 unit tests pass. Effect on dev not measured yet (replay waits for VR's prediction). |
| [D77](#d77-2026-12-15-per-field-wrong-value-cap-missed-on-dev-accepted-break-it-rerun-next) | 2026-12-15 | Phase 4b done criterion 3: color 4.1% and refresh rate 3.5% wrong values on dev (cap 3%) accepted, not fixed after test; break-it rerun on every matched page runs before sign-off | Measurement | Medium | In force | Overall dev 1.4% (cap 1.5%) met; test already scored once. |
| [D76](#d76-2026-12-15-four-small-field-fixes-claudes-rules-handed-over-by-vr) | 2026-12-15 | Unitless "Diagonal 21.5" read as inches when safe; Ultrawide 4K = 5120x2160; a page naming other refresh rates makes the value "low"; two joined colors = partial | Field rules | Low | In force | Dev replay: accuracy 97.5% -> 97.4%, coverage 64.9% -> 64.7%; both wrong refresh rates now "low"; high accuracy 99.1% -> 99.4%; review 67 -> 69. |
| [D75](#d75-2026-12-15-a-0-port-entry-in-the-answer-key-is-not-scored-vr) | 2026-12-15 | A port type the key lists with count 0 ("DVI: 0") is not scored: the monitor has none, so there is nothing to extract | Scoring | Low | In force | Dev ports values 283 -> 251. Overall coverage up about half a point on every run (D74 run 64.4% -> 64.9%); accuracy unchanged. |
| [D74](#d74-2026-12-15-held-pages-as-a-last-resort-reviews-and-search-results-rejected-vr) | 2026-12-15 | A held page (short code only) is a last resort at low confidence if its head names our brand and the page has the type word; reviews, blogs, forums and comparisons rejected; search-results pages rejected; root() fix for co.uk domains | Matching and search | Medium | In force | Dev: accuracy 97.1% -> 97.5%, coverage 66.2% -> 64.4%, wrong values 1.7% -> 1.4% (both within the tie); usable products 102 -> 97. |
| [D73](#d73-2026-12-15-every-web-search-names-the-product-type-vr) | 2026-12-15 | Every web search names brand, model code and the product type word ("monitor", from the category settings); the part code stays in the first search only | Matching and search | Low | In force | One-product test (Fujitsu L17-7, 2 credits): postcode pages gone; no usable page (results were other Fujitsu monitors). No rerun of the earlier searches. |
| [D72](#d72-2026-12-15-a-bot-check-page-is-a-block-vr) | 2026-12-15 | A short "Verify you are human" page sent with HTTP 200 counts as a block ("blocked: bot check") and its site is skipped for the rest of the run | Matching and search | Low | In force | Offline re-check: 28 pages relabelled from "not our product" (displayspecifications.com 16, Icecat sites 7, newegg 2, buyitdirect.ie 2, laptopsdirect 1); usable products unchanged (102). |
| [D71](#d71-2026-12-15-no-rule-for-family-code-only-pages-known-risk-every-icecat-site-off-limits-vr) | 2026-12-15 | No rule for pages that match only on a shared family code (Acer B247Y review): logged as a known risk; every Icecat site is off-limits | Matching and search | Low | In force | Rules measured on 123 usable pages: the cheapest one that catches the review costs 1 likely-right page; the wider ones cost 25 to 40 products. The 7 Icecat country pages already downloaded were all rejected, so no number changes. |
| [D70](#d70-2026-12-15-dev-run-with-the-phase-4b-pages-claudes-calls-handed-over-by-vr) | 2026-12-15 | Dev run with 4b pages: library page first, else best 4b page (manufacturer, then most specs); other-source values capped at medium; pages only, prompt unchanged (D57 later) | Matching and search | Medium | In force | Dev: accuracy 98.4% -> 97.1%, coverage 48.5% -> 66.2%, wrong values 0.7% -> 1.7%; 84 of 100 dev products with a page. |
| [D69](#d69-2026-12-15-page-check-fixes-and-a-second-looser-search-vr) | 2026-12-15 | Page-head code match skips dots (not between two digits); "needs browser" only for nearly empty pages, else "too few specs"; a second search with brand + model code only; browser parked | Matching and search | Medium | In force | Offline re-check: usable products 82 -> 84 of 129, none lost. Loose search, one-product test: 2 credits, 0 new candidates. |
| [D68](#d68-2026-12-15-staged-download-manufacturer-first-capped-fallback-vr) | 2026-12-15 | Staged download: stage 1 = manufacturer pages first, stop at the first usable one, else at most 3 other downloads; skip blocked sites. Stage 2 only for products left with nothing, decided after stage 1 | Matching and search | Medium | In force | 128-product search kept 1,264 candidates (about double the estimate); downloading all was 70 to 100 min and about 1 million downloads at 100k products. |
| [D67](#d67-2026-12-15-sibling-pages-are-held-not-used-vr) | 2026-12-15 | A page whose head shows another part code or version tag of our model's family is held (kept apart, not used), not thrown away | Matching and search | Medium | In force | Re-check of the 52 test pages: only the Acer sibling moved (usable to held); 0 wrong pages, known 4 of 5. Built on the same 10 it is measured on. |
| [D66](#d66-2026-12-14-search-service-for-the-page-finder-tavily-free-plan-claude) | 2026-12-14 | Page finder search: Tavily free plan only; Firefox (Playwright) for JavaScript pages. Sitemaps tried and dropped (too big for large brands); not Brave (card), Claude API search (paid), DuckDuckGo or SearXNG (scraping) | Tools, repo and docs | Medium | In force | Sitemap run stopped at 1.7 GB, brand 7 of 17. Tavily key not created yet. |
| [D65](#d65-2026-12-14-page-finder-checks-generic-spec-count-and-icecat-copy-check-on-every-page-claude) | 2026-12-14 | Page finder checks (Claude): a generic number-plus-unit count decides whether a page has specs; an Icecat-copy check runs on every page, manufacturer sites included | Matching and search | Medium | In force | Built and tested offline: `enrichment/page_checks.py`. Ernitec's own site scores 0.82 (shows Icecat's table). |
| [D64](#d64-2026-12-14-phase-4b-source-priority-manufacturer-first-then-the-best-regional-source-vr) | 2026-12-14 | Page sources in priority order: manufacturer page or spec PDF (any country site), then the most relevant other source for that model where it is sold; Icecat copies excluded; VPN not used to get past blocks | Matching and search | High | In force | Answers Q11. Replaces D29's "manufacturer only" for 4b. |
| [D63](#d63-2026-12-14-phase-4b-pages-first-then-one-extraction-run-no-stop-rule-vr) | 2026-12-14 | Phase 4b: get every page we can first, then one extraction run; no stop rule, no page-count floor | Scope | High | In force | Source rules for the search (retailers, regional sites) still open (Q11). |
| [D62](#d62-2026-12-14-screen-size-stays-strict-445-is-not-45-vr) | 2026-12-14 | Screen size stays strict: 44.5 vs "45-inch" is a near miss, shown separately, not right | Field rules | Low | In force | Reaffirms the requirements rule; no rescoring. |
| [D61](#d61-2026-12-14-dimensions-are-sorted-into-width-x-height-x-depth-in-code-vr) | 2026-12-14 | Dimensions are put in standard order in code: largest = width, smallest = depth, middle = height | Field rules | Medium | In force (built 2026-12-15) | Phase 4b cheap part. |
| [D60](#d60-2026-12-14-a-resolution-quoted-from-an-up-to-claim-is-rejected-in-code-vr) | 2026-12-14 | A resolution whose quote says "up to" is rejected in code, not left to the prompt | Field rules | Low | In force (built 2026-12-15) | Phase 4b cheap part. |
| [D59](#d59-2026-12-14-parked-runs-8-bit-closed-hosted-model-moved-to-phase-6-vr) | 2026-12-14 | Parked Phase 4 runs: the 8-bit 4B is closed; the hosted model moves to Phase 6 | Scope | Low | In force | Phase 4 criterion 7 met. |
| [D58](#d58-2026-12-14-the-pipeline-keeps-the-4b-instruct-decided-without-waiting-for-phase-4b-vr) | 2026-12-14 | The pipeline keeps the Qwen3 4B Instruct; decided now, not after Phase 4b | Model | High | In force | All four models tie, with and without a page (#30); the 4B is fastest and sends the fewest to review. Confirmed on test: 8B 91.0% vs 4B 93.0% accuracy, 83 vs 63 to review. |
| [D57](#d57-2026-12-13-video-ports-count-inputs-only-outputs-are-their-own-type-vr) | 2026-12-13 | Video ports (DP, HDMI) count inputs only; an output such as DisplayPort Out is its own type. Replaces D26's ports line | Field rules | Medium | Parked 2026-12-15 | Measured: Icecat already follows it (DP out is its own field), key needs no fixes; 1 dev value affected; not worth a full prompt rerun now. |
| [D56](#d56-2026-12-13-gemma-3-12b-as-a-third-extraction-model-20-dev-products-first-vr) | 2026-12-13 | Gemma 3 12B (Google) added as a third extraction model, on the same 20 dev products first; never judges its own answers | Model | Medium | Done | Run on 20 dev: ties with the 4B on accuracy and coverage, more rejected values, about 2.5 times slower (D58). |
| [D55](#d55-2026-12-13-llm-as-judge-is-in-phase-4-as-a-check-on-disagreements-vr) | 2026-12-13 | LLM-as-judge is in Phase 4: a local model sorts each disagreement into model wrong, answer key wrong, or same value written differently; its calls are compared with VR's hand-check | Measurement | Medium | Done | Gemma 3 12B (blind A/B, can't-tell option) agreed with VR on 12 of 32 values (38%); #27 broke. The judge is not used. |
| [D54](#d54-2026-12-13-try-promptfoo-as-a-toy-our-scorer-stays-the-source-of-truth-vr) | 2026-12-13 | Try one eval tool, Promptfoo, as a toy on about 10 dev products; our own scorer stays the source of truth | Tools | Low | Done | Toy run 2026-12-14, 10 dev products, 4B and 8B: built-in "contains" checks passed resolution 1 of 10, color 0 of 9, screen size 4 of 10, and could not separate the models; our scorer plugged in as a Python check gave 7 of 10 products with no wrong value for each. A tool runs and reports; what counts as right stays our domain rules. |
| [D53](#d53-2026-12-13-phase-4-done-criteria-vr) | 2026-12-13 | Phase 4 done criteria (7 items) | Measurement | Medium | Done | All 7 met; Phase 4 signed off by VR 2026-12-14 (`docs/phase4-results.md`). |
| [D52](#d52-2026-12-13-same-prompt-thinking-off-vr) | 2026-12-13 | Model comparisons run on prompt p4 unchanged; thinking off except in the thinking run: one change at a time | Model | Medium | In force | `--model` option and `think: false` added; 4B answers unchanged by it (smoke test). |
| [D51](#d51-2026-12-13-when-is-one-model-better-vr-option-c) | 2026-12-13 | Comparing models: a gap under about 3 points is a tie; values where the two models disagree are hand-checked | Measurement | High | In force | |
| [D50](#d50-2026-12-13-phase-4-narrowed-8b-and-4b-thinking-first-no-paid-models-vr) | 2026-12-13 | Phase 4 narrowed: Qwen3 8B and the 4B Thinking first; 8-bit and hosted parked; no paid models | Scope | High | In force | 8B downloaded (`qwen3:8b-q4_K_M`, 5.2 GB); dev run done. |

### After Phase 3 (2026-12-08 to 2026-12-09)

| ID | Date | Decision | Type | Impact | Status | Result |
|---|---|---|---|---|---|---|
| [D49](#d49-2026-12-09-second-category-deferred-monitors-go-through-phase-4-first-vr) | 2026-12-09 | Second category deferred: monitors go through Phase 4 (or 5) first; category to be picked later, before Phase 6 | Scope | High | In force | Next phase is Phase 4 (model benchmark). |
| [D48](#d48-2026-12-08-open-questions-on-the-spec-docs-answered-vr) | 2026-12-08 | Open questions on the spec docs: keep "impact"; food golden set English only, other rows skipped by a language check; keep `not_applicable` for food | Scope | Medium | In force | Language check and `not_applicable` to be built with food. |
| [D47](#d47-2026-12-08-docs-restructure-requirements-functional-spec-numbered-decisions-vr-asked-claude-picked-the-names) | 2026-12-08 | Docs restructure: spec files renamed by what they answer, functional spec added, decisions numbered with an index | Tools, repo and docs | Low | In force | Found two gaps between requirements and code (non-English text, `not_applicable`). |

### Phase 3: confidence and review (2026-12-07 to 2026-12-08)

| ID | Date | Decision | Type | Impact | Status | Result |
|---|---|---|---|---|---|---|
| [D46](#d46-2026-12-08-a-general-engine-one-settings-file-and-one-rules-file-per-category-vr) | 2026-12-08 | General engine: one settings file and one rules file per category | Architecture | High | In force, changed by D49 | Monitor knowledge moved out of the code; replays identical before and after (400 rows). Second category: deferred and reopened (D49). |
| [D45](#d45-2026-12-08-cross-field-check-refresh-rate-vs-resolution-vr-agreed-from-break-it) | 2026-12-08 | A refresh rate whose quote names another resolution is rejected (cross-field check) | Field rules | Medium | In force | Break-it: 2 of 3 wrong refresh rates now caught. Dev unchanged. |
| [D44](#d44-2026-12-08-a-rejected-field-alone-no-longer-sends-a-product-to-review-vr) | 2026-12-08 | One or two rejected fields alone don't send a product to review | Review | Medium | In force, to revisit with more data | Dev review 76 to 60. Test: products with a rejected field were not more often wrong elsewhere (5.1% vs 8.2%). |
| [D43](#d43-2026-12-08-which-levels-go-to-review-vr-phase-3-step-4) | 2026-12-08 | Low always reviewed, medium sampled at 20%, high published | Review | High | In force | Test: 63 of 100 products to review; 12 of 13 wrong values among them. |
| [D42](#d42-2026-12-07-confidence-levels-built-and-measured-on-dev-claude-building-vrs-design) | 2026-12-07 | Confidence levels built; calibration table in the scorer | Review | Medium | In force | Right: high 99.7%, medium 94.5%, low 83.3% on dev; 98.7%, 92.2%, 84.6% on test. |
| [D41](#d41-2026-12-07-confidence-levels-draft-design-vr-from-the-walk-through-of-the-9-wrong-dev-values-written-up-by-claude) | 2026-12-07 | What makes a value high, medium or low | Review | High | In force | Order held on test: high above medium above low. |
| [D40](#d40-2026-12-07-phase-3-confidence-uses-three-coarse-levels-growing-the-golden-set-parked-vr) | 2026-12-07 | Three coarse levels, not a fine score; growing the golden set parked | Review | Medium | In force | Levels separate on test; medium and low ranges still overlap. |

### Phase 2: manufacturer pages (2026-12-06 to 2026-12-07)

| ID | Date | Decision | Type | Impact | Status | Result |
|---|---|---|---|---|---|---|
| [D39](#d39-2026-12-07-six-rules-before-phase-3-vr-approved-the-list-claude-built-and-measured) | 2026-12-07 | Six field rules before Phase 3 (ports split, range top value, two-color quotes, aspect ratio, panel list, without-stand row); prompt p4 | Field rules | Medium | In force | Dev hallucination 1.3% to 1.0%, accuracy 97.0% to 97.9%. |
| [D38](#d38-2026-12-07-ports-count-every-socket-by-socket-shape-vr-withdrawn-the-same-day) | 2026-12-07 | Ports count every socket | Field rules | Low | Withdrawn | Withdrawn the same day: it contradicted the answer key. Replaced by the ports split (D39). |
| [D37](#d37-2026-12-07-wrong-product-check-is-part-of-the-scorer-vr) | 2026-12-07 | Wrong-product check built into the scorer | Measurement | Medium | In force | Every scored run reports it: own page 38 of 38 on dev, 34 of 34 on test. |
| [D36](#d36-2026-12-07-fuzzy-tier-settings-test-library-method-claude-delegated-by-vr) | 2026-12-07 | Fuzzy search settings (title vs page head, threshold 0.70); how the test library was built | Matching and search | Medium | In force | Suggestions right: 2 of 5 on dev, 2 of 11 on test. Threshold is fragile. |
| [D35](#d35-2026-12-07-fixes-after-the-dev-page-tier-error-analysis-vr) | 2026-12-07 | Fixes after the dev page error analysis (spec-sheet inch size, decimal comma, unit from the quote, several-models pages and page errors to review) | Field rules | High | In force | Dev hallucination 2.4% to 1.3%, accuracy 92.2% to 97.0%. |
| [D34](#d34-2026-12-07-strict-tier-finds-its-page-by-library-search-whole-code-name-match-vr) | 2026-12-07 | Strict tier searches the whole library by model name, as a whole code | Matching and search | High | In force | 0 wrong-product matches on dev and test. |
| [D33](#d33-2026-12-07-hp-pages-with-a-broken-certificate-chain-stay-not-found-vr) | 2026-12-07 | HP pages with a broken certificate stay "not found" | Matching and search | Low | In force | 4 dev products without a page. |
| [D32](#d32-2026-12-06-guards-for-with-stand-dimensions-and-upstream-usb-vr) | 2026-12-06 | Dimensions without stand only, USB downstream only; unclear = blank and flagged | Field rules | Medium | In force | Pilot page tier: hallucination 4.5% to 0%, coverage 77.8% to 73.3%. |
| [D31](#d31-2026-12-06-strict-match-key-is-the-model-name-part-code-optional) | 2026-12-06 | Match key is the model name; part code optional | Matching and search | High | In force | Pilot: 4 of 10 exact matches. 0 wrong-product matches later. |
| [D30](#d30-2026-12-06-library-pages-plain-download-plus-pdf-spec-sheets-blocked-pages-are-not-found) | 2026-12-06 | Library: plain downloads plus PDF spec sheets; blocked pages are "not found" | Matching and search | Medium | In force | Pages for 52 dev and 43 test products, plus 22 sibling pages. |
| [D29](#d29-2026-12-06-phase-2-design-manufacturer-pages-only-exact-match-first-anything-not-exact-goes-to-review) | 2026-12-06 | Phase 2 design: manufacturer pages only, exact match first, anything not exact goes to review | Architecture | High | In force | Test coverage 30.5% to 42.3%, hallucination 1.1% to 2.0%, 0 wrong-product matches. |

### Phase 1: extraction from seller text (2026-12-01 to 2026-12-02)

| ID | Date | Decision | Type | Impact | Status | Result |
|---|---|---|---|---|---|---|
| [D28](#d28-2026-12-02-final-phase-1-prompt-is-p3) | 2026-12-02 | Final Phase 1 prompt is p3 | Model | Low | Replaced by p4 (D39) | Same scores as p2. Test: hallucination 1.2%, accuracy 90.4%, coverage 30.5%. |
| [D27](#d27-2026-12-02-an-ollama-outage-stops-the-run-instead-of-failing-every-product) | 2026-12-02 | An Ollama outage stops the run instead of failing every product | Architecture | Medium | In force | No more mass error rows; rerunning resumes. Two tests replay the break. |
| [D26](#d26-2026-12-02-refresh-rate-definition-dell-correction-dp-out) | 2026-12-02 | Refresh rate = highest at native resolution, no overclock; Dell key fix; DP Out counts | Field rules | Medium | In force | Prompt p3. Looser port counting rejected: ports hallucination would go 0.7% to 2.6%. |
| [D25](#d25-2026-12-02-one-call-vs-seven-call-experiment-moves-to-phase-4) | 2026-12-02 | One-call vs seven-call experiment moved to Phase 4 | Scope | Low | Open (Phase 4) | Phase 1 to 3 use one call per product. |
| [D24](#d24-2026-12-02-color-word-check-and-prompt-p2-measured-separately) | 2026-12-02 | Color must name a color (code); prompt p2 | Field rules | Medium | In force | Color hallucination 3.1% to 0%; products flagged 74 to 47. |
| [D23](#d23-2026-12-02-model-code-decoding-dropped) | 2026-12-02 | Model-code decoding dropped | Field rules | Medium | In force | Screen size coverage 32.3% to 29.3%, hallucination unchanged. |
| [D22](#d22-2026-12-02-vr-approved-the-build-time-calls) | 2026-12-02 | Build-time calls approved; unknown brand noted, not flagged | Field rules | Low | In force | No measured change. |
| [D21](#d21-2026-12-02-context-guard-a-cut-prompt-is-an-error-not-a-quiet-answer) | 2026-12-02 | A prompt cut off by the context limit is an error, not a quiet answer | Architecture | Medium | In force | A silent failure made loud. Context stays 8,192 tokens. |
| [D20](#d20-2026-12-02-fixes-after-the-first-dev-run-dev-p1-a) | 2026-12-02 | Fixes after the first dev run; the model's raw answer is kept for replay | Architecture | High | In force | Replay measures a code fix in seconds, with no model call. Used for every rule change since. |
| [D19](#d19-2026-12-02-evidence-check-ignores-curly-vs-straight-quotes-and-dash-types) | 2026-12-02 | Evidence check treats curly and straight quotes alike | Field rules | Low | In force | Real quotes no longer rejected as inventions. |
| [D18](#d18-2026-12-02-save-as-you-go-and-resume-in-phase-1-network-pause-in-phase-2) | 2026-12-02 | Save as you go and resume | Architecture | Medium | In force | A stopped run resumes without losing finished work. |
| [D17](#d17-2026-12-02-phase-1-done-criteria-no-target-score) | 2026-12-02 | Phase 1 done criteria, no target score | Measurement | Medium | Done | Met: test hallucination 1.2% at 30.5% coverage (VR's bar: about 2% at 30%). |
| [D16](#d16-2026-12-02-extraction-logic-spec-v1-agreed-docsphase1-extraction-designmd) | 2026-12-02 | Phase 1 extraction design agreed | Architecture | High | In force, partly changed since | Built as designed. Not found alone never flags a product. |
| [D15](#d15-2026-12-01-github-repo-starts-private) | 2026-12-01 | GitHub repo starts private | Tools, repo and docs | Low | In force | Changes D5. Prepared for public on 2026-12-08; the switch is VR's. |
| [D14](#d14-2026-12-01-phase-1-model-is-qwen3-4b-instruct-via-ollama) | 2026-12-01 | Extraction model: Qwen3 4B Instruct, 4-bit, via Ollama | Model | High | In force, Phase 4 compares | About 7 s per product. Bigger and hosted models are compared in Phase 4. |
| [D13](#d13-2026-12-01-run-models-with-ollama-not-lm-studio-or-raw-mlx) | 2026-12-01 | Run models with Ollama | Model | Medium | In force | Also serves the embedding model since Phase 2. |

### Phase 0: setup, scope, dataset, spec (2026-11-27 to 2026-11-28)

| ID | Date | Decision | Type | Impact | Status | Result |
|---|---|---|---|---|---|---|
| [D12](#d12-2026-11-28-when-sources-disagree-pick-the-higher-trust-source-and-log-the-conflict-provisional) | 2026-11-28 | When sources disagree, keep the higher-trust value and log the conflict | Field rules | Medium | In force, provisional | The manufacturer page beats seller text. Whether the higher-trust source is right more often is not measured yet. |
| [D11](#d11-2026-11-28-screen-size-is-scored-strictly-near-misses-tagged) | 2026-11-28 | Screen size scored strictly; near misses tagged | Measurement | Low | In force | 24 for 23.8 counts as wrong; near misses shown separately. |
| [D10](#d10-2026-11-28-spec-v2-agreed) | 2026-11-28 | Spec v2 agreed (leakage rule, hallucination as the headline metric, rejected status) | Scope | High | In force, updated since | Basis for all scoring. Now `docs/requirements.md`. |
| [D9](#d9-2026-11-28-golden-set-is-frozen-by-an-id-list-content-stays-local) | 2026-11-28 | Golden set frozen by an ID list; content stays local | Data | Medium | In force | The same 200 monitors in every phase. |
| [D8](#d8-2026-11-28-golden-set-input-is-a-plain-seller-style-feed-same-for-every-phase) | 2026-11-28 | Golden set input is a plain seller-style feed, the same for every phase | Data | High | In force | Phase scores are comparable. Phase 1 is an honest low baseline (30.5% coverage). |
| [D7](#d7-2026-11-28-strict-upcgtin-match-moves-from-phase-1-to-phase-2) | 2026-11-28 | Strict UPC/GTIN match moved from Phase 1 to Phase 2 | Scope | Low | Replaced by D31 | Matching uses model names, since most input has no barcode. |
| [D6](#d6-2026-11-28-category-is-monitors-8-scored-fields-pending-icecat-check) | 2026-11-28 | Category is monitors, 8 scored fields | Scope | High | Changed by D46 | The engine is now general; monitors is the first category. |
| [D5](#d5-2026-11-27-public-repo-personal-notes-stay-local) | 2026-11-27 | Public repo; personal notes stay local | Tools, repo and docs | Medium | Changed by D15 | Private notes never committed. |
| [D4](#d4-2026-11-27-dataset-is-open-icecat) | 2026-11-27 | Dataset is Open Icecat | Data | High | In force | 200-monitor golden set. The key has errors: 6 of 30 hand-checked dev products. |
| [D3](#d3-2026-11-27-use-one-claude-code-install-desktop-app) | 2026-11-27 | One Claude Code install (desktop app) | Tools, repo and docs | Low | In force | None to measure. |
| [D2](#d2-2026-11-27-commit-email-is-the-github-noreply-address) | 2026-11-27 | Commit email is the GitHub noreply address | Tools, repo and docs | Low | In force | History holds no personal email (checked 2026-12-08). |
| [D1](#d1-2026-11-27-install-tools-with-homebrew) | 2026-11-27 | Install tools with Homebrew | Tools, repo and docs | Low | In force | None to measure. |

## Entries, newest first

## D96. 2026-12-16: Fresh rerun results, and an offline flaw fixed (Claude)
- **Run:** the 45 fresh products, two passes (D92 run as approved by VR: "Yes, run it"), 80 Tavily credits. Results in `docs/phase5-results.md` ("Fresh rerun").
- **Flaw found:** pass 2 (offline) filled fewer values than pass 1. Cause: offline, a page never saved was refused before the "site blocked earlier" check, so blocked brand sites used up the 5 download tries. Fixed in `validation/round_b.py` (block check first); pass 2 rerun as `fresh2` (0 credits).
- **Effect on earlier numbers:** the D92 before/after and D93 model runs were offline with the same flaw. Rerun of the old 30 and 10 test monitors with it fixed (`regress2`): 96% accuracy, 69% coverage, 2 wrong out unseen (B7, a page for a different VASAGLE model), against 97%, 67%, 0. The fix comparison itself (base vs fix) and the model comparison (D93) were not rerun.
- **Result (fresh2):** accuracy 85%, coverage 50% (headphones 78%, monitors 62%, apparel 50%, furniture 20%, bookshelves 12%), 6 wrong values out unseen (4 where the brand page and VR's key disagree, 2 sizes read from the title).

## D95. 2026-12-16: VR's 75-product answer key, converted to the tool's values (VR)
- **What happened:** VR built and filled one key for all 75 products (`validation/labels/answer_key_75_updated.xlsx`), so the template step was dropped. The old 30 are unchanged (150 of 150 values the same).
- **Problem:** many fresh values were free text ("zipper", "classic fit", "QD-OLED", "18.6 kg (41 lbs)", port lists). Scored as written, the tool would lose points for wording, not for wrong values.
- **Picked:** `validation/convert_key_75.py` writes `answer_key_75.csv` (same shape as the 30-product key, ids from `products.csv`), with every non-format change listed in the script and noted per row. VR's picks for 3 cells ("Yes, use your picks"): A3 Dickies fit relaxed (VR wrote "original / relaxed"), A6 Barbour fit slim ("tailored"), F1 Aeron depth 71.88 cm (overall depth from VR's note; 42.55 was the seat depth).
- **Applied by the existing rules, flagged for VR:** monitor dimensions are without the stand (monitor settings, D61): taken from VR's notes for 7 monitors; Apple, Corsair and Planar give only the size with the stand, so "unknown". Ports counted by the tool's types; a USB-C port that takes video from the computer or charges it counts as "USB-C up" (M1's "2x USB-C (90W PD + upstream)" read as 2 up, the least sure call).
- **Result:** 245 fresh values, 7 unknown, 76 converted, all values the tool can output. Expected tool misses, not key errors: Steelcase depth is a range (the key has the largest, the tool reads the first number); four monitors' exact sizes (31.6, 31.5, 23.8, 23.6) vs the title's 32 or 24.

## D94. 2026-12-16: Field lists for apparel and furniture (VR)
- **Problem:** the fresh rerun (D92) has 10 apparel and 5 furniture products, and neither category had a field list. Claude's first drafts had five holes: sleeve_length does not exist for pants (counts as a miss), fabric weight is rarely published (VR found it for only 7 of 10 t-shirts even on brand pages), closure and main material are ambiguous for mixed products (zip and studs; wood frame and velvet cover; marble top and metal base), and office chair height is a range.
- **Options:** Claude's first drafts (truer to "written before pages", but coverage would measure missing fields, not the tool), or revised lists where every field applies to every product.
- **Picked (VR, "go ahead with the revised draft"):** apparel: material (highest share), material_percent, fit, closure (zip, buttons, elastic, pullover; zip if both), care (machine wash, hand wash, dry clean, wipe clean). Furniture: frame_material (what holds it up: wood, metal, plastic), width, height (highest setting if adjustable), depth in cm, weight in kg with one decimal. Brand comes with the product and is never scored.
- **Drawback accepted:** swapping fabric weight for care picks an easier field; it is the more common catalog field, but the choice was made after knowing fabric weight is hard to find. Furniture has only 5 products (25 values): one miss moves its score 4 points.
- **Details:** closure and care take the value named first in the text ("zip fly with button closure" is zip; "dry clean only. Do not machine wash" is dry clean); the longest-phrase fix (finding 12) picked the wrong one in a test. Known limit: "button and zip fly" reads as buttons. No type word in searches or the held-page check: the titles already name the product (shirt, pants, chair, sofa), and "clothing" or "furniture" is rarely written on a product page.
- **Result:** 24 sample sentences read as intended (offline, no model). Not yet run on any page.

## D93. 2026-12-16: The 4B stays for reading pages; 8B and Gemma 12B tested again (VR)
- **Why tested:** finding 16 (the model misses values on the page); Phase 4 tested models on seller text only, monitors only. VR asked for Gemma 12B as well as the 8B ("do all 3"), this one time.
- **Result:** same 40 products, saved pages, all fixes on. 4B 97% accuracy, 67% coverage, 26 rejected, 11 s per product; 8B 96%, 63%, 47, 24 s (one wrong value out unseen); Gemma 94%, 63%, 31, 40 s. Gemma is better only on t-shirts (68% vs 64%).
- **Picked:** the 4B stays. Model size does not fix the misses; Gemma is not used again unless the task changes.

## D92. 2026-12-16: Build all Phase 5 fixes behind switches, one fresh rerun (VR)
- **VR's constraint:** 495 of 1,000 Tavily credits left; no rerun per fix. Build everything, then one rerun on 20 to 30 fresh products.
- **Picked (VR "yes, start building"):** 10 clear fixes (findings 2, 6 to 13, 21) and 6 design items with Claude's picks (1 one-product check, 4 variant cap at medium, 14 weight with cable left blank, 15 "no" from the brand's full spec page at medium, 16 compare 4B and 8B on saved pages, 21b spec words count little). Not now: domain scorecard (3, parked), review load (18, measured), key rows (19, VR), test discipline (20, how we work).
- **How:** each fix has a switch (`ENRICH_FIXES=all` or a list); off = the engine as before. Round B runner gets `--offline` (saved searches and pages only) and an answer cache (`data/validation/answer_cache.jsonl`), so a fix run reuses model answers. Baseline = an offline run with all switches off.
- **Drawback accepted:** many changes at once; if a number drops, switch fixes off one at a time. Monitor fixes are confirmed on dev monitor pages before they count (D86, D88).

## D91. 2026-12-16: Coverage target 95% in every category; acceptance is a human call (VR)
- **VR's point:** the target is above 95% coverage for every category, whatever it is. Electronics (headphones, monitors) publish their specs almost everywhere, so low coverage there is a pipeline problem. For categories with few pages (white-label goods, local toys, jewelry, bookcases), lower coverage can be accepted, but that is a human decision after the enrichment run, not a per-category target or a rule in the tool.
- **Where we are (Round B, long titles, pooled):** headphones 77%, t-shirts 60%, bookcases 54%, monitors 47%, overall 57%.
- **Claude's caution:** one page per product will not reach 95%; that needs several sources per product (a second page, PDFs, feeds). Coverage only counts values the answer key says exist.

## D90. 2026-12-16: Round B scope: blocking and a matching score (VR)
- **From:** Round A (`docs/phase5-results.md`: 13 of 30 lost at the code filter, 4 wrong products, 2 out unseen at high), Claude's architect and tech-lead reviews, and three review rounds with VR. The plan grew to 22 items and was cut back to 8 (rule 9).
- **Picked (VR): the 8 parts.**
  1. Blocking: keep a search result if the brand and at least half our identity words are in it, or our real code is. Identity words = title words before the first comma, minus brand, filler words and attribute words (taken from the field list's value patterns, so no new list per category). Shelf counts and sizes are not codes.
  2. Download up to 5 by rank (brand site, spec pages and PDFs, the rest), blocks respected; stop early on a clear brand-site match.
  3. Score per page: two-way word overlap (how many of our words are on the page; how many of the page title's words are ours), codes match with a variant ending (TAH4205BK) and inside PDF text; brand required (page or exact brand site). No free pass for brand sites.
  4. Useful page: mentions at least 2 of our fields (replaces "at least 5 specs" for this round).
  5. Choose: highest score x source trust.
  6. A weak match (below the strong mark) is capped at medium, so it goes to review.
  7. Long pages: a 16,000-token window and the page cut to its densest spec part.
  8. Field setting "pick the largest" (battery: longest playtime); full seller titles (D89); the loose search is the full title without "specifications".
- **Cut on review:** the variant rule (no field in the 4 categories varies by color) and a special "extra model word" penalty (the two-way overlap covers it).
- **Measurement, set before the run:** pass mark tuned on about 100 dev-monitor pages labeled by Claude (labels checked against the answer key where possible); never tuned on the 30 or the 10 test monitors. A free extra run on the saved short-title searches separates the matcher's effect from the titles'. Success (D79): at least 15 of 30 right page, no wrong product's values out unseen, and the 10 test monitors not worse than 4b.
- **Where:** the matcher is a new engine module, `enrichment/matching.py`, used only by `validation/round_b.py`; the current pipeline path is untouched.
- **Known bias:** Claude picked the 30, wrote their titles and grades them (#48); stated in the results.
- **Later:** GTIN as input and identity key, content feeds (Icecat by GTIN), a second page for low confidence, the model as tie-breaker.

## D89. 2026-12-16: The 30 products get full seller titles (VR)
- **VR's point:** a catalog team's input is what sellers send: long titles that identify the product ("Nike Sportswear Club Men's Short Sleeve T-Shirt, Black"), not "Nike Club" or "HP 24uh". Searches must use the full title.
- **Done:** the 30 titles rewritten by Claude from memory, leaving out details it was not sure of (finishes, sizes); old titles in the scratchpad copy and in git history. The 10 monitors keep their Icecat titles (control, D86).
- **Order (VR):** Round A on the short titles finished first (baseline, `docs/phase5-results.md`); the 30 rerun with the new titles after the filter redesign.
- **Known effect:** long titles carry some answers (cotton, crew neck), as real catalog titles do; the text step will look better and the web step matter less.
- **Loose search:** the full title without "specifications" (Claude's shortened version dropped, VR).

## D88. 2026-12-16: No predictions in Phase 5; run all 40, then tune (VR)
- **Picked (VR):** no predictions and no hand checking this phase. VR's view: a week of work ended in review findings that it isn't a tool yet; Phase 5 is to find out whether it works, and to tune it until it does. "Let's go ahead and do this check."
- **Effect:** CLAUDE.md rule 3 paused for Phase 5. Round A started on all 40 (monitors first, as the control), caps 30, 40, 50 and 50 credits per category (estimate about 115). H1 rerun with the "gm" unit; its first output kept in `data/validation/h1_before_gm/`.
- **Tuning (Claude's limit, stated to VR):** fixes are tried on the 30 new products (that is Round B). The 10 monitors are held-out test products: nothing is tuned on them, or they stop being a fair check.
- **Grading check (#48), handed to Claude:** Claude grades the 10 monitors' values without the answer key first, then compares with the key. The agreement rate says how far Claude's grades of the 30 can be trusted.
- **Claude's view, for the record:** the monitor work is not wasted: 93.6% accuracy on held-out test. What the review found is that it is not yet general; that is what this phase measures.

## D87. 2026-12-16: Claude grades the Phase 5 values, not VR (VR)
- **Picked (VR):** no hand checking by VR this phase. In VR's words: hours of review went in, and they led to review findings that the work is not yet what a tool needs. Claude grades.
- **Replaces:** "VR's check is the truth" and "VR checks the sheet" in `docs/phase5-plan.md`.
- **Risk (Claude):** the grader is the same system that built and tuned the pipeline, so it may be too kind to it. That is assumption #48; how it is checked is proposed separately and waits for VR.
- **Monitors:** scored by the existing scorer against the answer key, no grader needed.

## D86. 2026-12-16: 10 golden test monitors as a control (VR)
- **Why (VR):** evaluate monitors too. **Why it helps (Claude):** monitors are the home category. If they also do badly in Round A, the runner or the D82 search broke something; if not, the other failures belong to their categories.
- **Options:** M1 10 golden test monitors (answer key, scored automatically, product by product against 4b); M2 10 new monitors (hand checking, no baseline). VR leaned to M2 on the worry that the model was trained on the golden monitors; it was not (the model is used as downloaded; rules and prompt were tuned on dev only; test was held out and scored once). **Picked (VR): M1.**
- **Which 10:** only the 52 test monitors whose 4b page came from web search (34 had a library page, 14 none), so both runs do the same job. Drawn with `random.Random(2026).sample` from the sorted 52: ic-119546896 (ASUS PA24ACRV), ic-120077292 (Nilox NXM344KD11), ic-130536256 (Samsung M70F), ic-14527716 (Philips 229C4QHSW), ic-28495459 (HP 24uh), ic-33273024 (Lenovo T2364t), ic-37632281 (LG 27MP48HQ-P), ic-38023341 (HP Z23n G2), ic-39284599 (Samsung C32F391FWU), ic-93475666 (Samsung LS27H650FDUXEN). In 4b: 4 manufacturer pages, 5 other sites, 1 held page.
- **Only the runner changes (Claude):** monitors keep their descriptions, the built-in monitor settings and the Icecat copy check, as in 4b. Compared with `data/runs/clean-after-test-page.csv` (the run behind the 93.6% headline).
- **Cost:** about 20 to 25 credits.

## D85. 2026-12-16: Download order kept, decided after Round A (VR)
- **Question:** when the brand's site blocks us (Sony, assumption #46), should big retailers (Best Buy, B&H) come before spec sites like fullspecs.net? Raised last session on the belief that fullspecs.net gave the wrong battery.
- **Found (Claude, 2026-12-16):** the page was right ("30 Hrs (NC On), 40 Hrs (NC Off)"); the model copied both; the number reader takes the first number (`re.search` in `enrichment/normalize.py`), so 30. An extraction error, not a source error. Best Buy (result 5) and B&H (result 13) were in H1's results but never downloaded.
- **Options:** A keep the order, decide after Round A; B retailers second now (needs a typed retailer list, a manual step, ruled out; based on 1 product); P probe Best Buy and B&H for H1 first (2 downloads, no credits).
- **Picked (VR): A.** VR expects Best Buy, B&H and Amazon to block us too (assumption #47). Retailers second would only reorder: a blocked site falls through to the next, costs no credit and doesn't count toward the cap of 3.
- **For Round A:** tag each wrong value as "bad page" or "bad extraction", so the order can be judged on 30 products. Easy to change later: one function (`rank` in `validation/round_a.py`), saved search results.
- **Not decided here:** "take the largest number" for a "longest" field is an engine change; logged as a Round A finding, fix considered for Round B.

## D84. 2026-12-16: Local commits allowed again, GitHub still paused (VR)
- **Picked (VR):** "locally you can commit"; GitHub is decided later, maybe on a separate branch. Replaces the local half of the 2026-12-15 pause (CLAUDE.md rule 8).
- **Note:** commits go on `main` locally; switching branches would also move the other session working in the same folder. A branch can be made from these commits when pushing.

## D83. 2026-12-16: Download cap 3 vs 20, measured in one run (VR)
- **Question (VR):** the D68 design is a hard cap of 3 other pages, then the loose search; why does Round A download up to 20?
- **Found:** the 4b numbers were made with the stage 2 pass (cap 20, D68) included, so a Round A with cap 3 alone would be stricter than the pipeline it is compared with.
- **Options (Claude):** A cap 3 only; B 3 then 20, as run in 4b; C as B, plus a log of where the first usable page came (0 = manufacturer, n = n-th other download).
- **Picked (VR): C.** One run gives both counts. Limit: a product found only past 3 by the first search might also have been found by the loose search under cap 3; not tested.

## D82. 2026-12-16: Search 20 results, brand site first, no brand list (VR)
- **Found (H1, Sony WH-1000XM5, first Round A run):** the pipeline used a UK shop page (shipping weight read as the product weight, 770 g) while Sony's own spec pages were results 7, 8 and 9. Sony was not in `data/brand_sites.csv`, a list typed for the 20 monitor brands, so its site counted as any other. Claude did not check the 30 brands against that list before the run; VR caught it.
- **Found (Tavily docs, 2026-12-16):** a search returns 0 to 20 results, default 10; a basic search costs 1 credit whatever the number. Ten was the default, never questioned.
- **Picked (VR's design):** one search for 20 results; rank all of them before downloading: the brand's own site first, then spec pages and PDFs, then the rest; stop at the first page that passes. A typed brand list is ruled out (a manual step per brand).
- **How the brand's site is known (Claude, VR agreed):** the site name is the brand (sony.co.uk for Sony), loose on endings (levi.com for Levi's, bushfurnitureusa.com for Bush Furniture); a brand of 3 letters or fewer must match exactly (hon.com, not honda.com). If none of the 20 results is on the brand's site: one search "<brand> official website" (saved per brand) and the product query on that site only. How often that happens is counted.
- **Built in:** `validation/round_a.py` only; the engine is unchanged until Phase 5 says it carries over.
- **H1 rerun:** 20 results, 11 on Sony's sites; all 7 Sony sites tried answered 403 (blocked; left alone, D30). fullspecs.net used: 3 values right, battery 30 h where the field asks the longest (40 h), weight "250 gm" removed (unit "gm" not in the field list). Product went to review.

## D81. 2026-12-15: What happens with each review finding
Findings F1 to F20 are in `docs/review-phases-0-to-4b.md`.

| Where | Findings |
|---|---|
| **Fixed** (D78) | Confidence cap, brand level, lost rejection reasons, scores without brand, outdated docs |
| **Tested in Phase 5** | F1 (web steps on products outside the golden set, with throwaway code), F4 to F7 (is it the same product, do the page checks hold), F11, F12, F14 (a category from a field list only) |
| **Phase 6, if Phase 5 says go** | F2, F10 (any file in, a readable file out), F8, F9, F13 (less checking), F15, F16, F18 (no lost data, safe values), F17 (speed) |
| **Phase 7** | F19 (start command, licence, site and data terms), hosted model compared with the local one |
| **Before any new score is quoted** | F3 (a fresh, sealed test set) |
| **Open, VR** | F20 (a backup of the data folder) |

**Suggested by Claude, not decided:** checking by value instead of by product (F9); fields that publish on their own only after a person has checked enough of them (F13); a small hosted model instead of the local one for a shipped tool; structured catalogs such as Icecat as a source in real use (it can't be one here, it is the answer key). Each comes back to VR when its phase needs it.

## D80. 2026-12-15: Who the tool is for, and how big (VR)
- **Asked by the review:** "product" can mean very different sizes.
- **Picked (VR):** a standalone tool for catalog teams who are not technical. Product file in, filled fields out, from their own text and the web. Simple, and as automatic as possible. Any category, worked one category at a time. At most about 100,000 products in total; batches mostly under 10,000; for now under 1,000. First a useful tool; it does not have to be a full product.
- **Cost:** a paid search plan or a new key comes when the tool is ready. Testing stays small and free.
- **Effect:** very large scale is out of scope. Free search (1,000 credits a month) is enough for tests only.

## D79. 2026-12-15: Phase 5 is a validation phase (VR)
- **Problem:** after two weeks on Phases 0 to 4b, the review found that the web half only runs on the 200 golden monitors, and that nothing shows whether the work is useful for other products. Hardening it now (the planned Phase 5) could mean hardening something that doesn't work outside monitors.
- **Options:** (a) harden first, as planned; (b) build one command for any file first (Claude's first suggestion); (c) a small test with real products before building anything; (d) stop here and write it up.
- **Picked (VR):** (c), as its own phase, not as "4c". Goal in VR's words: validate whether the two weeks of work are useful or not, and whether it is possible to build this into a tool that is useful.
- **Why:** three reviews gave opinions; only real products give evidence. It is small, and either answer is worth having.
- **What it decides:** at least half of the products get the right page, and no wrong product's values would go out unseen: build the tool (Phase 6). Otherwise: change how pages are found, or limit the tool to products with model numbers.
- **Phase numbers move by one:** 5 validation (new), 6 the tool path and hardening (was 5), 7 upload page and API (was 6), 8 agent version, pilot and write-up (was 7). Phases 0 to 4b keep their numbers and results. **In entries before D79 and in older results docs, "Phase 5", "6" and "7" mean today's 6, 7 and 8.**
- **Replaces:** the part of D49 that put the second category after Phase 4 or 5 and before Phase 6. Three small categories now come first.

## D78. 2026-12-15: Fixes from the Phase 0 to 4b review (Claude, VR said go)
- **Confidence cap leak:** values from a non-manufacturer page are capped at "medium", values from a held page at "low" (D70, D74). The caps only acted on fields with status `found`. Ports keep their good counts under `rejected` or `partial` when one port type fails a check, so those counts stayed "high" on 11 dev and 12 test products in the saved runs. **Fix:** the caps now follow the value (did it come from this page?), not the status.
- **Brand was capped by mistake:** brand is copied from the input and is "high" by rule (D41), but the same code lowered it on 33 dev and 34 test products. A lowered brand could also send a product to review. **Fix:** brand is never capped.
- **Rejection reasons were lost:** the checks wrote a reason, then the page tier rebuilt `review_reason` without it. **Fix:** a `<field>_reason` column that travels with the value through the merge. A resume into a file with other columns now stops with a message instead of mixing layouts.
- **Headline scores leave brand out:** brand is always right, so it lifted every average. The scorer prints EXTRACTED (without brand, the headline from now on) and OVERALL (with brand, to compare with earlier phases). Phase 4b test, same saved run: accuracy 94.4% becomes 93.6%, coverage 61.9% becomes 56.4%, high confidence 97.5% becomes 96.7%.
- **Not done:** no rerun or replay. Test stays as scored in Phase 4b, before these fixes.

## D77. 2026-12-15: Per-field wrong-value cap missed on dev, accepted; break-it rerun next
- **Problem:** Phase 4b done criterion 3 said no field above 3% wrong values on dev. After test was scored once: color 4.1%, refresh rate 3.5%. Overall 1.4% (cap 1.5%) and accuracy 97.4% (within 3 points of 97.9%) are met. Criterion 4's break-it rerun on every matched page was not done (the hand-check of all 23 wrong test values found 0 wrong-product pages).
- **Options:** (a) accept the field miss with reasons and run the break-it check before sign-off; (b) fix color and refresh rules first, then re-measure dev.
- **Picked (VR):** (a).
- **Why:** test is already scored; fixing fields now would be tuned with test in view and test could not be scored again fairly. The misses have known causes: colors from shop pages (kept as is, VR earlier today) and refresh rates from family pages (#36; D76 already sends other-rate pages to "low"). The break-it rerun is local and free.
- **Result:** criterion 3 logged as missed on two fields, carried to the next phase; sign-off waits on the break-it rerun and the phase story.

## D76. 2026-12-15: Four small field fixes (Claude's rules, handed over by VR)
- **Why:** carry-over check before closing 4b (rule 10b). Of the 4b design list's leftovers, 5 were already built (hyphen and Chinese inch units, 10 to 100 inch range, color depth not a color, "Raven black"). VR chose to fix 4 of the 6 open ones and handed the rules to Claude; none caused any of the 12 wrong dev values.
- **Rules:** (1) a screen size quote with a size word and a bare number ("Diagonal 21.5", unit only in the table heading) is read as inches only if the page writes other sizes in inches and never gives the screen size in cm; (2) "Ultrawide 4K", "WUHD", "5K2K" = 5120x2160, before plain 4K; (3) D45 option 2: if the page states other single refresh rates than the one taken (ranges and the 50/60 Hz mains line ignored), the value stays but is "low", so the product goes to review (honest dual-mode pages are caught too); (4) a color quote joining two colors ("Black/Blue", "Black, Red") is partial and goes to review; a shade written as one name ("dark blue gray") is one color.
- **Measured (dev replay, no model calls; `dev-fix4-page-b` against `dev-4b-pages-b`):** (1) 4 screen sizes now read from the page (were text answers at "low", now "high"; all right); (2) no golden product has 5120x2160; (3) 11 refresh rates made "low": both wrong ones (Dahua 165, LG 75) plus 5 right and 4 unscored; a first version also caught ranges written with spaces or words ("56 - 76 Hz", "48 bis 75 Hz") and was tightened; (4) 2 colors made partial, both right before (a black-and-red monitor, a "choose white, pink, blue or green" page).

| | Before | After |
|---|---|---|
| Accuracy | 97.5% | 97.4% |
| Coverage | 64.9% | 64.7% |
| High / medium / low accuracy | 99.1 / 95.5 / 96.0% | **99.4 / 96.0 / 88.9%** |
| To review | 67 | 69 |

- **Read:** within the tie on accuracy and coverage; the confidence levels now order the way they should (low is the least accurate). Items not fixed, recorded as known limits: mini DisplayPort, Thunderbolt and USB-C direction (a prompt change, goes with D57); non-English quotes (assumption #3 holds in practice).

## D75. 2026-12-15: A 0-port entry in the answer key is not scored (VR)
- **Found (VR's question: do monitors without some ports pull coverage down?):** no for missing types, since only the port types the key lists are scored. But the key also lists ports a monitor does not have, with count 0: on dev 31 "DVI: 0" and 1 "HDMI: 0" (32 of 283 port values). The prompt says never to write 0 for an unmentioned port (it was a source of made-up values), so these could never be filled and always counted as misses.
- **Picked (VR, Claude's pick):** skip count-0 entries when scoring. Option not taken: keep scoring them (ports coverage understated by design).
- **Re-scored offline (overall, dev):**

| Run | Coverage before | Coverage after | Accuracy |
|---|---|---|---|
| Baseline fix-dev-page | 48.5% | 48.9% | 98.4% (same) |
| D70 dev-4b-pages | 66.2% | 66.8% | 97.1% (same) |
| D74 dev-4b-pages-b | 64.4% | **64.9%** | 97.5% (same) |

## D74. 2026-12-15: Held pages as a last resort; reviews and search results rejected (VR)
- **Held pages (VR):** 6 products had only held pages; VR read them: 5 named our monitor, 1 was a Liverpool postcode page. **Picked (VR's stricter test):** a product with no usable page may use a held page whose head names our brand and whose text has the type word (category settings); every value read from it is "low", so the product goes to review. **Claude found two gaps, VR agreed:** comparison pages ("several models") are never a last resort; a search-results page (Amazon "1-16 of 34 results for ...") is rejected everywhere (offline: 0 usable, 1 held, 2 rejected pages hit). **Then a third:** after reviews were rejected, our Acer B7 B247Y fell back to a held Currys page for the Vero B247Y (another part code). **Picked (VR):** short-code held pages only, never a sibling with another part code. Cost: the Philips 190S1SB (test) keeps no page.
- **Site types (VR asked why we read review sites):** usable non-manufacturer pages by kind, with dev values right / wrong: shops 42 pages, 36 products, 55 / 2; spec databases 20, 19, 36 / 2 (colors); reviews, blogs, forums 8, 6, 9 / 2 (the Vero wrong-product page); manual sites 11, 10, 7 / 0. **Picked (VR):** reject reviews, blogs, forums and comparisons; keep shops, spec databases and manual sites. **Ruled out:** famous retailers only (most right shop pages are regional sellers; a list needs upkeep and favours some countries). Rule: a word check on the page head and address ("review", "vs", "blog", "forum", "test" ...), manufacturer pages exempt; caught 13 of 15 review-type pages on the saved pages, no other page hit. Offline: usable products 102 -> 97 (dev 51 -> 47).
- **Bug found (Claude):** `root("www.philips.co.uk")` gave "co.uk", so every .co.uk site counted as a Philips manufacturer page (Currys Business) and Philips "manufacturer" searches were not limited to Philips. Fixed; 3 rows relabelled; no usable page affected.
- **Replay:** the page tier now replays a saved answer when the same 4b file is read again (named in the saved row), so a dev rerun asks the model only about changed pages (this one: 1 call, 39 s).
- **Dev run (dev-4b-pages-b; VR skipped the prediction):**

| | D70 (dev-4b-pages) | D74 (dev-4b-pages-b) |
|---|---|---|
| Accuracy | 97.1% | **97.5%** |
| Coverage | 66.2% | **64.4%** |
| Wrong values (halluc.) | 1.7% | **1.4%** |
| To review | 69 | 67 |
| High / medium / low accuracy | 99.1 / 94.9 / 95.7% | 99.1 / 95.5 / 96.0% |

- Both changes are within the 3-point tie (D51). The last resort gave 1 dev product (Acer X32X, pcbuilder.net page): 4 values, all right, all "low".

## D73. 2026-12-15: Every web search names the product type (VR)
- **Found (VR, reading the held pages):** the Fujitsu L17-7's only held page was a Liverpool postcode page ("L17 7"). The loose search (D69) sent "Fujitsu L17-7" with no product type: 0 of 90 loose queries and 26 of 278 first queries had "monitor". Claude's miss when designing the loose search; the page checks hid it (assumption #37).
- **Picked (VR's rule):** every query names the product, its model code, its brand and what kind of product it is. The type word comes from the category settings (`search_word = "monitor"`), so the tool stays category-neutral; it is not added when the title already has it. **Claude settled the open point:** "model number" = the title's model code in both searches; the part code stays in the first search only (in the loose search it would undo the loosening).
- **Ruled out:** a fixed list of electronics sites (category-specific, needs upkeep, misses the small shops that gave usable pages).
- **One-product test (ic-918411, 2 credits, VR predicted both "sure"):** "Fujitsu L17-7 monitor" brought no postcode pages (right). It found no usable page (wrong): the results were data sheets of other Fujitsu monitors and generic "Fujitsu monitors" listings; 4 downloads, all not our product. With a rare code the type word pulls results toward the brand's monitors in general. Earlier searches are not rerun: their junk was already caught by the checks.

## D72. 2026-12-15: A bot-check page is a block (VR)
- **Problem:** some sites answer an automated client with a "Verify you are human" page and HTTP 200. The identity check found no code in it and labelled it "not our product", which overstated wrong-product pages and kept us asking sites that had said no (D30).
- **Measured (Claude, 513 saved pages):** 28 bot-check pages, all labelled "not our product": displayspecifications.com 16, Icecat country sites 7 (off-limits since D71), newegg 2, buyitdirect.ie 2, laptopsdirect.co.uk 1. None of these sites ever gave a usable page, so no product or score changes. 1 longer page has such a word and is left alone.
- **Picked (VR):** count them as blocks (Claude's pick). Leaving them was the other option (no cost, wrong labels). Getting around them is ruled out (D30).
- **Rule:** a page under 6,000 characters (head plus text) with a bot-check phrase ("verify you are human", "just a moment", "captcha", "access denied" and a few more) is "blocked: bot check", checked before identity; `refused()` treats it like a 401/403/429, so the site is skipped for the rest of a staged run. Offline re-check: 28 relabelled, usable products 102 before and after. 4 tests added (226 pass).

## D71. 2026-12-15: No rule for family-code-only pages (known risk); every Icecat site off-limits (VR)
- **Problem:** the Tom's Hardware review of the Acer **Vero** B247Y passed every check as our Acer **B7** B247Y bmiprx: Acer uses "B247Y" in two series, the code has 5 characters (so the short-code rule does not apply), and review sites print no part code. It gave 2 wrong values (24", 120 Hz), both medium.
- **Rules measured (Claude, saved pages, 123 usable pages):** (A) hold any page matched on the family code alone, with no part code, barcode or version tag anywhere on it: 40 products lose their page (102 -> 62). (A') the same for shop and review sites only: 25 products (14 dev). (C) hold when our version tag is missing: catches it, costs 1 page, but only 2 of 200 titles have a tag. (F) series clash, the word before the code differs ("Vero" vs our "B7") and ours is absent, manufacturer pages exempt: catches it, costs 1 likely-right page (Acer "Everyday G246HYL"). A looser "extra word before the code" rule fires on 29 of 123 pages, almost all harmless (UltraGear, ThinkVision). The product's own description has no size or refresh rate to compare; comparing with Icecat is ruled out (answer key). Spot check of 4 other family-code-only pages against the key: all right.
- **Picked (VR):** no rule; log it as a known risk (#36). The other-source medium cap and review flag stay the safety net. Claude had picked F; VR chose not to add a rule fitted to one example.
- **Also picked (VR):** every Icecat site is off-limits, not only icecat.biz/.com/.co.uk. Icecat country sites (icecat.us, .es, .dk, .lu) had come through the open search. `page_search.off_limits()` drops any host with an "icecat" label; the known ones are also in Tavily's exclude list; `page_verify` skips off-limits candidates. 18 such candidates were in the list: 7 downloaded, all rejected as not our product, 11 never tried. No result changes.

## D70. 2026-12-15: Dev run with the Phase 4b pages (Claude's calls, handed over by VR)
- **Asked (VR, before a break):** after the loose search, take the decisions the run needs and run the 4B on all 100 dev products with the new pages.
- **Loose search result (D69 design):** 44 products, 88 credits, 243 new addresses, 176 downloads; **14 more products usable** (VR predicted at least 10, think so: right; Claude 2 to 4: wrong). Usable 84 -> **98 of 129** (dev 47, test 51 from 4b). Hand-check of the 14 titles: 12 right; 2 doubtful (Acer B247Y: a Tom's Hardware review of the Vero B247Y, and a generic "Acer B247Y" spec page).
- **Calls made (each on VR's revisit list):**
  1. **Page choice:** the Phase 2 library page when the library lookup finds one; otherwise the product's best usable 4b page: manufacturer source first, then the most specs. Held pages are never used.
  2. **Other-source cap:** a value read from a non-manufacturer page is at most "medium" (D64's proposal). Manufacturer 4b pages keep the normal levels.
  3. **Pages only:** prompt p4 and the Phase 4 text answers unchanged (replayed: `fix-dev-text`, saved page answers replayed where the page is the same); D57 and other prompt changes not built first. Why: D57 needs answer-key corrections that VR should see, and one change at a time keeps the page effect measurable. Costs D63's "one run": D57 needs its own run later.
  4. **Doubtful pages kept**, scored both ways, not removed by hand (the tool must run with no manual work). A rule for them is VR's to design.
  5. **Pages too long for the model** stay page errors (flagged for review, text answer kept), as in the baseline.
- **Result, dev, same scorer** (`dev-4b-pages`, baseline `fix-dev-page` re-scored today):

| | Baseline | All pages | Manufacturer pages only | All, without the 2 doubtful |
|---|---|---|---|---|
| Dev products with a page | 37 | 84 (3 page errors) | 47 | 82 |
| Accuracy | 98.4% | **97.1%** | 97.9% | 97.5% |
| Coverage | 48.5% | **66.2%** | 52.7% | 64.7% |
| Wrong values (halluc.) | 0.7% | 1.7% | 1.0% | 1.4% |
| To review | 55 | 69 | | |
| High / medium / low accuracy | 99.7 / 94.7 / 89.5% | 99.1 / 94.9 / 95.7% | | |

- **Accuracy drop is within the 3-point tie (D51); coverage +17.7 points.** Most of the gain comes from non-manufacturer pages (52.7% with manufacturer pages only).
- **The 9 new wrong values (all hand-read):** 2 from a wrong-product page, the doubtful Acer B247Y review (24" and 120 Hz: it is the Vero B247Y, not our B7 B247Y bmiprx). 4 color, where the page and the answer key disagree (Dell S2721D, HP E233 and Dahua pages say silver, Samsung T35F says dark blue gray; the key says black or grey: possibly key errors, #6). 1 refresh rate read from a range ("121-165 Hz", Dahua; key 144). 1 HDMI count (LG E2442V). 1 screen size from marketing class "19 in" for an 18.5-inch Philips (manufacturer page, "high"). 7 of the 9 are "medium", so the cap did its job.
- **Open for VR:** ~~a rule that catches the B247Y kind of page~~ (D71: no rule, known risk); ~~whether the color disagreements are key errors~~ (VR, 2026-12-15: keep as is; color from shop and review pages was 10 right, 3 wrong on dev, already capped at medium; no key correction made, the Samsung "dark blue gray" case included); ~~the 19 vs 18.5 case~~ (VR: D62 stays strict).
- **Reviewed by VR (2026-12-15, after D71 to D74):** all five calls kept. Page choice is extended by D74 (short-code held page as last resort); the doubtful-pages call is settled by D74 (the Vero review is rejected as a review page; the productchart B247Y page is right and stays); the medium cap, the pages-only run (D57 next, its own run) and page errors for over-long pages stand.


## D69. 2026-12-15: Page check fixes and a second, looser search (VR)
- **Found (Claude, on saved pages, no downloads):** (1) the page-head code match ignored spaces and hyphens but not dots, so part codes with dots (Acer UM.JX2EE.P04, BenQ 9H.LCGLB.QPL) never matched a page head, even a title naming our exact code; (2) "needs browser" meant "fewer than 5 specs", not "empty page": most such pages were full support pages, blogs or videos; (3) 34 of 180 "not our product" pages are bot checks or empty (all 15 from displayspecifications.com say "Verify you are human" with status 200); (4) Icecat's own sites are not off-limits. Assumption #35 broke.
- **Picked (VR):** fix (1) and (2) now; a second search; certificate test. **Parked for discussion after these fixes (VR):** bot-check pages as blocks (3), what happens to held pages, Icecat off-limits (4), the other design points. **Parked (VR, Claude agreed):** the browser for nearly empty pages; expected gain 0 to 2 products for a large extra install.
- **Dot rule:** between two characters of our code the head may have spaces, hyphens, underscores or dots, but never a dot between two digits, so a screen size like "23.8" never reads as the code "238" (break-it tests added). Offline re-check: 6 pages from not-our-product to usable, 1 held to usable; usable products **82 -> 84 of 129** (Acer Nitro XZ2, BenQ DL2020), none lost. The old library (Phase 2) lookup is unchanged.
- **Label rule:** under 5 specs and under 3,000 readable characters = "needs browser", else "too few specs" (Claude's threshold, from the measured pages: JavaScript shells had 0 to 2,000 characters, support pages 4,000 and up). 29 pages relabelled; 8 products left with a truly empty page.
- **Certificate test (VR's OK, 2 connections):** HP's datasheet server (h20195.www2.hp.com) sends the wrong middle certificate (HP's private chain instead of the DigiCert one that signed it), so strict clients fail; a server fault, browsers patch over it. www.fujitsu.com now verifies fine. The failed Fujitsu addresses were laptop and workstation data sheets (wrong products), and the HP datasheet products already have a page, so a fix gains 0 golden products now. **No fix built.** Never turn verification off. Later idea: add the one missing DigiCert certificate to our trust list, if HP datasheets matter at scale.
- **Loose search (VR's design):** brand plus the title's model code(s) only, no part code, no other words; the part code when the title has none. New results are added to a product's candidates; earlier ones are kept. One-product test (Acer V7 V247YABIV, no candidate before): 2 credits, 2 s, 20 results, **0 kept**: every result was another variant (V247Y A, Gbmipx, E) or acer.com (off-limits). 280 of 1,000 monthly credits used.

## D68. 2026-12-15: Staged download: manufacturer first, capped fallback (VR)
- **Problem:** the 128-product search kept 1,264 candidates, 1,207 to download (median 10 per product): 70 to 100 minutes now, about 1 million downloads at 100,000 products.
- **Options (Claude):** A download all; B stop at the first usable page, manufacturer first (no ceiling per product); C top 5 per product in search order.
- **Picked (VR's design):** manufacturer candidates first, stop at the first usable page; if none, at most 3 other pages; skip a site that blocks us. A hard ceiling per product (manufacturer candidates + 3), so cost is predictable at scale. Then a **stage 2** only for products left with nothing, chosen after seeing stage 1 (next fallback pages, browser for "needs browser" pages, better search text for generic titles).
- **Fixes Claude raised, agreed:** only a fully usable page stops the search (held and needs-browser pages don't); a thin page (under 15 specs) is kept but the manufacturer search goes on; fallback counts real downloads, skipped sites don't count; a site is skipped after a refusal (401, 403, 429) or 2 timeouts.
- **Not allowed in stage 2:** a browser to get past a site that blocks plain downloads (D30). The browser is only for pages that loaded but came back nearly empty (JavaScript).
- **Given up:** how often retailer pages are siblings for products that already have a manufacturer page; a product whose only good page is 4th or lower among other results.
- **Later idea (Claude):** a per-site pass rate, to skip sites whose pages never pass (displayspecifications.com failed every time in the 10-product test).
- **Stage 1 result (2026-12-15):** of 128 products, 76 got a usable page (dev 33, test 43), 5 held, 12 needs browser only, 25 every page rejected, 1 blocked, 1 dead links, 8 with no candidate kept by the search. 85 usable pages: 38 from manufacturer search, 47 from open search.
- **Hand-check of every usable title: wrong products got through.** Clearly wrong: 6 pages for 5 products (Philips 170B2Y matched on "1280X1024", a resolution read as a model code, page is the 17S1AB; Samsung M70F 32-inch page for our 43-inch; two 22-inch T35F pages for our 27-inch; MSI MAG 242C for our MPG Artymis 242C; Fujitsu P24-8 WS Neo for our P24-8 WE PRO). Two pages cover several models (NEC LCD52VM/72VM/92VM manual, HP M27fq/M27fd sheet). Three possible variants (Lenovo T2224z other part code, Fujitsu B19-5 vs B19-5 ECO, Acer VG271U vs VG271U P). Main cause: short family codes (4 characters: T35F, M70F, 242C, P24-8) match every size and series of a family. Open, VR to design (rule 1).
- **Fix (VR chose Claude's rule, 2026-12-15):** a page matched only on a code of 4 characters or fewer is held unless our part code is also on the page (`page_verify.strong_match`, `SHORT_CODE = 4`); a resolution is never a model code (`library.UNIT_LIKE`). Re-check: all 6 wrong pages out, 3 right pages held too (Acer X32X, HP 27xw, HP 24uh); usable products 76 -> 68. Not fixed: 2 multi-model pages, 2 possible variants. The short-code rule and the check below now live in `library.py` and apply to both the download check and the library lookup.
- **Multi-model fix (Claude's design, VR handed it over, 2026-12-15):** a page head that names another code of our family (same first 3 characters, at most 1 character longer or shorter, not a longer or shorter form of our own codes) is held as several models (`library.other_models`). Catches the NEC LCD52VM/72VM/92VM manual and the HP M27fq/M27fd sheet. Cost: the old library page for the Dell U2717D (dev) is no longer used; it is a U2717D sheet that compares it with the older U2715H, so the bezel spec of the other model is on the page. Library lookup: 72 -> 71 pages used; no other product changed.
- **Stage 2, first part (VR said start it, 2026-12-15):** the same staged download with the fallback cap raised to all open results (`--fallback 20`), stopping at the first usable page. 31 leftover products had untried pages, 148 at most; no search credits, no model. One-product test (Fujitsu P24-8 WE PRO): 27 s, usable page with our exact part code. Not in this part: the browser for nearly empty pages, and better search text for generic titles (they need VR's decision).
- **Stage 2 result:** 123 pages tried, 16 new usable; usable products 66 -> 82 of 128. Hand-check: 0 wrong products, 1 weak source (a forum thread for the HP v185ws). Left without a page: 17 all rejected, 12 needs browser only, 8 held only, 8 no search candidate, 1 blocked.

## D67. 2026-12-15: Sibling pages are held, not used (VR)
- **Problem:** the identity check (our model code in the page title or main heading) passes a sibling version of the same family. Tavily test: Currys page for "Acer Vero B247Y Gbmiprzx" (UM.QB7EE.G14) accepted for our "B247Y bmiprx" (UM.QB7EE.001).
- **Claude's draft:** reject when the head shows (A) a part code with the same start and another ending, or (B) a different version tag right after the model code (letters only, 4 or more, at most one vowel; off when our title has no tag). Only the head is read.
- **Picked (VR):** the same two signs, but such pages are **held** ("held: possible sibling"), not thrown away; what to do with them is decided later. Nothing held is used.
- **Cost, accepted:** regional versions that are really the same monitor (Philips 192E1SB1/94 vs our /01) are held too.
- **Open (Claude raised):** the tool must run with no manual work, so before the 128-product run, held pages need a rule (for example: use only if no other page, values capped at medium confidence; or a spec cross-check). Otherwise "decide later" means a person.
- **Re-check (2026-12-15):** 52 saved pages, no downloads. Only the Acer Currys page moved (usable to held, part code). 16 usable, 0 wrong. The 10-product test now meets the pass rule, but the fix was designed on these same pages, so the next batch is the real test.

## D66. 2026-12-14: Search service for the page finder: Tavily free plan (Claude)
- **Need:** the page finder must search on its own, so a person can run the tool with no manual work. Our own Claude web search can't be shipped with it. About 200 to 600 searches for the golden set.
- **Checked 2026-12-14 (web search):** Brave Search API dropped its free tier; it now gives a $5 monthly credit (about 1,000 searches) with a card on file, and bills above that. Tavily's free plan gives 1,000 credits a month with no card. DuckDuckGo has no official search API; code use means scraping its results page, which it rate-limits and does not allow (same line as D30). Bing's search API was retired in 2025.
- **Picked:** Tavily. Fits our volume, no card, so no surprise bill. The key is read from an environment variable or a local file that git ignores, never committed. VR creates the account.
- **Change if:** Tavily results miss manufacturer pages that a normal search finds; then compare with Brave on 20 products.
- **Updated same day (VR agreed):** manufacturer **sitemaps first** (the file a site publishes listing its pages, linked from robots.txt; open, free, no account), Tavily only for products the sitemaps don't find and for non-manufacturer pages (expected under 100 searches). robots.txt rules are respected. (Correction 2026-12-15: no code checks robots.txt today.) Headless browser for JavaScript pages: **Firefox through Playwright**. Considered and not used: Playwright driving a normal search page, and SearXNG (a self-hosted open-source search that queries Google and Bing behind the scenes). Both scrape search engines that don't allow it (D30), get blocked by CAPTCHAs or rate limits, and would not scale to a real 100,000-product catalog; SearXNG also needs a server. VR noted SearXNG would likely work at 200 products; the scale argument decided it.
- **Sitemaps dropped (2026-12-14, same evening):** run on 17 brands without a one-brand test first (Claude's miss). Big brands split their sitemaps into thousands of files of about 30 MB (ASUS index: 14,000+ files); the run used about an hour and 1.7 GB and reached brand 7 of 17 before it was stopped. **Tavily is the one search method** (free, no card, built for code). Brave needs a card; the Claude API's web search tool costs money; DuckDuckGo and SearXNG scrape. None of them is used. Whether Tavily finds the right pages is measured on its first run, on a small batch before all products. Lesson recorded: compare options on cost and test one item before any scaled run.
- **VR, 2026-12-15:** Tavily only; no Exa comparison up front (Exa, about 2,500 free searches a month, no card, is the fallback). The 10-product test is the validation, with the pass rule set before it runs: 5 products whose right page we already know, 5 without a page (mixed brands, Acer included). Pass = the right page in Tavily's results for at least 4 of the 5 known, and 0 wrong-product pages. Pass: search the 128 products without a usable page (62 dev, 66 test). Fail: the same 10 through Exa. Cap: stop and report past 15 minutes or 300 searches.
- **Test result (2026-12-15):** known 4 of 5, unknown 1 of 5, 1 wrong-product page (Acer sibling SKU: "Vero B247Y Gbmiprzx" vs ours "B247Y bmiprx", accepted by the identity check on the family code). Fail by the rule as set. The fault is in our identity check, not the search; next step waits on VR.

## D65. 2026-12-14: Page finder checks: generic spec count, and Icecat copy check on every page (Claude)
Technical calls made by Claude under VR's direction (2026-12-14) that the tool must run with no manual work and for any category. VR can veto.
- **Has specs?** Count the different "number + unit" values on the page (27 inch, 144 Hz, 4.5 kg, 1920 x 1080), at least 5. Replaces the monitor word list in `library_fetch.py` for the page finder; the old fetch statuses are left as they are, so Phase 2 to 4 numbers do not move. Measured on the saved library: usable pages 6 to 126 (median 30), JavaScript shells 0 to 7 (median 0). A bare inch mark is not counted (it matches HTML attributes such as `version="1.0"`). A page between 5 and about 15 is thin: kept only if nothing better is found.
- **Icecat copy?** Share of the product's Icecat spec rows whose feature name is followed, within 80 characters, by Icecat's own way of writing the value ("Display diagonal ... 54.6 cm (21.5")"). Yes/No rows are ignored. A score of 0.25 or more = copy, page not used. Measured: saved manufacturer pages at most 0.13 apart from one; synthetic retailer pages showing 30% of the Icecat table score 0.26 or more, 15% score about 0.14 (a partial copy that small gets through; accepted for now).
- **Runs on every page, not only retailers** (changes D64's guard). Found while measuring: Ernitec's own product page scores 0.82, so a manufacturer site can show Icecat's table. That page is not used today (its title has no model code).
- **Why generic matters:** a person running the tool on another category should not need a new word list.

## D64. 2026-12-14: Phase 4b source priority: manufacturer first, then the best regional source (VR)
- **Problem (Q11):** D29 allowed manufacturer pages only, because retailers often copy Icecat (our answer key). Under that rule the dev ceiling is about 86 products; VR's aim is a source for 95 to 98%.
- **Raised by VR:** many retailer and regional pages are clearly not Icecat copies. The goal is getting a real product page. Some models are sold only in certain countries (US, China), so the best page may be on a regional site.
- **Picked (VR):** per product, in order: (1) the manufacturer's product page or spec PDF, on any of its country sites; (2) if none, the most relevant other source for that model in a country where it is sold.
- **Guards (Claude, recorded with the decision):**
  - Same identity check on every page (D31): full model name in the page title or main heading. Wrong-product matches stay 0.
  - A non-manufacturer page is tested for being an Icecat copy before use and dropped if it is (#9, #34).
  - Each value keeps its source type (manufacturer or other). Scores are reported both ways, so the manufacturer-only number stays comparable with Phases 2 to 4.
  - Manufacturer wins any conflict. How much confidence a non-manufacturer value may get is decided when extraction is built (Claude's proposal: medium at most).
  - Same search method on dev and test; test scored once at the end.
- **VPN (offered by VR):** not used to get past a 403 or a bot block (D30 stands: a block is the site saying no, and a VPN rarely beats bot detection anyway). A region wall that every visitor from a country sees can be discussed case by case when one turns up.

## D63. 2026-12-14: Phase 4b: pages first, then one extraction run; no stop rule (VR)
- **Problem:** the 4b plan (`docs/phase4b-plan.md`) built the cheap extraction fixes first, ran the 4B on dev, then did the page work and ran again. It also proposed a floor of 48 dev products with a page and a stop rule (close 4b if the projection is under 45).
- **Raised by VR:** the goal is as many products with a usable page as possible (VR's aim: 95 to 98%), not a floor; get the pages first, then extract.
- **Picked:** all page work first (Acer probe, URL search, regional manufacturer sites, name matching), then the extraction fixes (D57, D60, D61, screen size, color, definitions), then **one** 4B dev run, then test once. Every product ends 4b with a usable page or a recorded reason why not. The 48 floor and the stop rule are dropped.
- **Why:** one model run instead of two; code-only fixes can still be measured separately by replay. Pages are the bottleneck (#28), so they come first.
- **Claude's caveat, recorded:** under the current source rules (manufacturer only, D29; never get around a block, D30) the dev ceiling is about 86 products, and overall coverage about 68% even with all 86, because a page fills about 75% of fields. 95% needs other sources (Q11) or people.

All three below came from reading the Gemma judge's reasoning and VR's hand-check notes (D55), 2026-12-14. Build: Phase 4b cheap part, together with D57, then one 4B dev rerun; test once at the end of 4b.

## D62. 2026-12-14: Screen size stays strict; 44.5 is not 45 (VR)
- **Raised by VR:** accept "45-inch" for a 44.5-inch monitor (marketing rounding).
- **Picked:** keep the requirements rule: accuracy stays strict, near misses (within 0.5 inch) are shown in their own column. About one value per run; loosening would shift every Phase 1 to 4 number. A catalog showing "45-inch" to shoppers is a display choice, not a data error.

## D61. 2026-12-14: Dimensions are sorted into width x height x depth in code (VR)
- **Problem:** pages list dimensions in different orders (Philips "806.1 x 114.7 x 356.5 mm" is width x depth x height). Models and the judge kept the page's order, so right numbers scored wrong.
- **Picked:** the size3d normalizer sorts the three numbers: largest = width, smallest = depth, middle = height. True for any landscape monitor without its stand. Applies to pipeline and scorer alike. Edge case: a portrait monitor (none in the golden set).

## D60. 2026-12-14: A resolution quoted from an "up to" claim is rejected in code (VR)
- **Problem:** the prompt says to ignore "up to" claims, but the 4B filled 3840x2160 from an Acer seller text "up to 4K" (truth 1920x1080). Confidence was low and the product went to review, so nothing wrong was published, but the rule leaked.
- **Picked:** a value check rejects a resolution whose quote contains "up to". A prompt instruction is a request; the check in code is the guarantee. The real fix for this product is its manufacturer page (Phase 4b).
- **Also (D57 note, VR):** outputs get explicit types, "DP out" and "HDMI out"; USB stays split into downstream and upstream.

## D59. 2026-12-14: Parked runs: 8-bit closed, hosted model moved to Phase 6 (VR)
- **Problem:** D50 parked two runs; D53 criterion 7 asks to run or close each.
- **8-bit 4B (Q8): closed.** Every comparison so far tied (D58, #30), so a tie is the likely result; a 4.5 GB download and a dev run would add little.
- **Hosted model (Gemini Flash or Groq free tier): moved to Phase 6**, not dropped. It needs an account and API key and sends product text to an outside service; Phase 6 already covers API keys, rate limits and token metering. The comparison to make there: local vs hosted on quality, cost per product and speed.

## D58. 2026-12-14: The pipeline keeps the 4B Instruct; decided without waiting for Phase 4b (VR)
- **Problem:** pick the extraction model (D53, criterion 6). On 2026-12-13 the decision was held until page coverage improved, on the idea that models could only differ once more products had a page.
- **Check first (2026-12-14, saved runs, no new calls):** split by page vs no page, the models tie in both groups. With a page (38 dev products): 4B 74.7% coverage, 98.2% accuracy; 8B 72.6%, 96.6%. On the 20-product runs all four land at 78.7% to 80.5% with a page. Without a page all sit at 27% to 29%. Assumption #30 does not hold, so waiting for Phase 4b would not change the answer.
- **Options:** Qwen3 4B Instruct (current), Qwen3 8B, Qwen3 4B Thinking, Gemma 3 12B; or wait for Phase 4b.
- **Picked:** keep `qwen3:4b-instruct-2507-q4_K_M`.
- **Why:** ties on accuracy, hallucination and coverage (D51); fastest (text tier about 8.5 s per product, against about 10 for the 8B, 22.5 for Gemma, 173 for Thinking); fewest products to review (63 of 100 dev, 74 for the 8B); the only model scored on test. The bigger models' extra review work comes from guessing wrong-type values on thin seller text (8B rejects 30.8% of no-page fields, the 4B 4.4%).
- **Caveats:** prompt p4 was tuned on the 4B's mistakes (#26), and at 97.9% dev accuracy no model can beat it by 3 points, so the tie rule favours the incumbent.
- **Effect:** Phase 4b is justified by coverage alone; no model rerun is planned after it. D57 (prompt p5) is unblocked.
- **Test check (2026-12-14, scored once):** the 8B on test: accuracy 91.0% (4B 93.0%), hallucination 1.9% (1.2%), coverage 43.5% (41.3%), 83 of 100 to review (63). Confidence levels hold about as well: high 98.2% right (98.7%), medium 91.6% (92.2%), low 78.6% (84.6%). A tie under D51; the decision stands.

## D57. 2026-12-13: Video ports count inputs only; outputs are their own type (VR)
- **Found in the D51 hand-check:** the ViewSonic VG2757V-2K datasheet lists "DisplayPort 1" and "DisplayPort Out 1". Under D26 (inputs and outputs both count) that is DP 2, and the models said 2; Icecat said 1. So Icecat does not follow D26 consistently either.
- **Options:** (a) keep D26, every socket counts; (b) inputs only, and an output (DisplayPort Out, HDMI Out) is its own type, as the upstream USB port already is.
- **Picked (b):** a DP Out is for daisy-chaining a second monitor, not for plugging in a computer, and only some (mostly business) monitors have one. A shopper asking "how many DisplayPorts?" means how many sources they can connect; counting the output would inflate that.
- **Size:** 4 dev and 5 test products mention a video output in the seller text or on the page.
- **Build (later):** a new type for outputs and new wording in `enrichment/categories/monitors/settings.toml` = prompt p5; check those 9 products' pages and correct the answer key in `corrections.csv`; scorer and tests for the new type; rerun.
- **When:** after the Phase 4 model decision, so the model comparison stays on one prompt (D52). Then only the chosen model is rerun on p5.
- **Hand-check effect:** row 1 (ViewSonic DP) is 1 under this rule: the answer key was right and the models were wrong.
- **Parked (VR, 2026-12-15, Claude's pick):** measured before building: Icecat already counts DisplayPort as inputs only and stores "DisplayPort out quantity" as its own field (7 golden products state 1: 3 dev, 4 test; no HDMI outputs in the golden set), so the answer key needs no hand corrections. In the D74 dev run the p4 wording ("inputs and outputs both count") caused 1 wrong value (ViewSonic DP 2, key 1). A prompt change would need new model calls for all 100 dev products (about 30 min) and mix a prompt effect into the page result. Gain about 0.1 point, below the tie (D51). The rule stands as decided; building it waits for a later prompt change. Options not taken: slim (prompt says inputs only) and full (plus "DP out" and "HDMI out" types, key from Icecat).


## D56. 2026-12-13: Gemma 3 12B as a third extraction model, 20 dev products first (VR)
- **Problem:** the 8B tied the 4B on accuracy but, when a product's text had no screen size, often put another value there (aspect ratio, resolution, curvature: 35 screen-size rejections against the 4B's few). Every model tried so far is Qwen, so it is unclear whether that is a Qwen habit or a hard task.
- **Options:** stop at Qwen; Gemma 3 12B (Google, another family, larger than the 8B, fits 16 GB when run alone); Llama 3.1 8B; Granite (IBM).
- **Picked:** Gemma 3 12B, under D52's rules (prompt p4 unchanged, thinking off). A 2-product smoke test first, then the same 20 dev products as the 4B, 8B and 4B Thinking; all 100 dev products only if it looks promising. Runs alone: no other model loaded at the same time.
- **Judge (D55):** Gemma never judges its own answers. If Gemma turns out to be a good extractor, a different model judges its values.
- **VR's prediction (before the run, 20 products):** accuracy about 97%, hallucination under 1%, coverage 60 to 65%, rejected under 8%, at least 10 to 15 minutes.
- **Why:** it separates family from size, and is the only option larger than the 8B that fits the Mac.

## D55. 2026-12-13: LLM-as-judge is in Phase 4, as a check on disagreements (VR)
- **Problem:** D53 left LLM-as-judge out. Our scorer marks a value wrong whenever it differs from the answer key, but about 20% of hand-checked dev products had an answer-key error, and some "wrong" values are the same value written differently. A person can't check every disagreement by hand, and assumption #27 (an LLM judge can stand in for a person) is untested.
- **Options:** leave it out; judge every field; judge only the fields where the model and the answer key disagree.
- **Picked:** judge only the disagreements. For each one, a local model reads the source text, the model's value and the answer key's value, and says which case it is: the model is wrong, the answer key is wrong, or the two are the same value written differently. Its calls are then compared with VR's D51 hand-check on the same values. Local and free only (D50). Our scorer stays the source of truth (D54); the judge's calls are a second opinion, not the score.
- **Why:** it tests #27 directly, and it shows how far the headline accuracy is held down by answer-key errors and format differences rather than model mistakes.
- **Open:** which model judges. Every local model so far is Qwen, and a judge from the same family as the model it grades tends to favour it (self-preference bias). A free local model from another family (Llama or Gemma, about 5 GB) is the fairer option.
- **Built and run (2026-12-14, design by VR):** Gemma 3 12B (another family, D56), `enrichment/judge.py`. It sees the field definition (ports per D57), seller text, saved page and two values labelled A and B in a fixed shuffled order, and answers A, B, same or can't tell, reasoning first. 32 values where the 4B or 8B disagreed with Icecat (dev 13, test 19), all hand-checked by VR. Judge prompt frozen before grading.
- **Result:** agreed with VR on **12 of 32 (38%)**. No position bias (A 14, B 17). It mostly sided with the extraction model's literal reading of the text ("up to 4K", "45-inch", "DisplayPort Out", the page's order of dimensions) and ignored the field definitions: it shares the extractors' blind spots. A grading bug (VR's true values read as raw text) was found and fixed before this count; it changed 2 rows. #27 broke; the judge is not used.
- **Why it missed (VR and Claude read 4 of its reasons, 2026-12-14):** not all of it is Gemma. Row 1 (Acer, "up to 4K"): the page was blocked and the seller text claims 4K, so from the sources it was given, 4K was defensible; VR found 1920x1080 elsewhere. Row 6 ("45-inch" vs 44.5): the field definition never says that marketing rounding loses to the exact figure. Row 20 (dimensions): it converted mm to cm correctly but kept the page's order (width x depth x height); our "no outside knowledge" rule stopped it from seeing that 11.5 cm can't be a monitor's height. Row 2 (DisplayPort Out): a plain failure to follow the inputs-only rule it was given. So some misses come from our setup (sources, definitions, instructions) and the 38% understates what a better setup might reach; it can't be retuned on these same 32 values without inflating the score.
- **Lesson:** an LLM judge reading the same text as the model it grades tends to make the same mistakes. Grading needs a check that differs in kind (a person, or rules in code), not a second model of the same kind.

## D54. 2026-12-13: Try Promptfoo as a toy; our scorer stays the source of truth (VR)
- **Problem:** Phase 4 listed "one eval tool (Promptfoo or DeepEval)". Our scorer already does the job, so a tool adds little to the numbers. VR wants to see how a real tool works and how its scoring differs from ours.
- **Options:** skip; Promptfoo (Node, YAML config, model and prompt comparison, works with Ollama, no account); DeepEval (Python, LLM-as-judge metrics, nudges toward a paid dashboard); RAGAS and Inspect AI (fit less); LangSmith and Braintrust (hosted, need an account, data leaves the Mac: out).
- **Picked:** Promptfoo, as a toy on about 10 dev products, 4B and 8B. Two ways: built-in checks only, then our normalizer plugged in as a custom Python check. Telemetry off (`PROMPTFOO_DISABLE_TELEMETRY=1`, `PROMPTFOO_DISABLE_UPDATE=1`).
- **Why:** the lesson is the split: a tool runs and reports; deciding what counts as right (Full HD = 1920x1080, port counts) is domain work we still own.

## D53. 2026-12-13: Phase 4 done criteria (VR)
1. Each model is run and scored like the 4B: dev first, then test once; prompt p4.
2. Side-by-side table: accuracy, hallucination, coverage, products to review, seconds per product.
3. The confidence levels still hold for a new model (high was right 98.7% on test for the 4B); if not, the review rule is re-tuned before any switch.
4. D51 applied: disagreements hand-checked.
5. VR's prediction compared with the result, with why it differed.
6. A decision: which model the pipeline uses from now on, and why.
7. A decision on the parked runs (8-bit, hosted): run or close.
- **Left out:** LLM-as-judge (open; proposed as a check on the D51 hand-check values). Moved into Phase 4 by D55.

## D52. 2026-12-13: Same prompt, thinking off (VR)
- **Problem:** prompt p4 was tuned on the 4B's dev mistakes, so it may suit the 4B better (assumption #26). The Qwen3 8B thinks by default; the 4B Instruct does not.
- **Options:** (a) p4 unchanged; (b) tune a prompt for each new model; (c) p4 unchanged, then read the new model's dev mistakes for signs the prompt confused it.
- **Picked (a), VR:** change one thing at a time. Tuning a second prompt changes model and prompt together, and the cause of any gap is lost. Thinking is off for the same reason, except in the run that tests thinking.
- **Caveat:** the comparison leans slightly toward the 4B Instruct; if another model still wins, the win is real, maybe understated. The 8B is also an older Qwen3 release than the 4B 2507, so "size" includes a small version change.
- **Built:** `--model` on `enrichment.run` and `enrichment.page_tier`; `"think": False` in every model call by default. Smoke test: the 4B's answers on 2 dev products are identical to `dev-p4-text`.

## D51. 2026-12-13: When is one model better? (VR, option c)
- **Problem:** 100 test products and an answer key wrong in about 20% of hand-checked dev products (#6, #7). A gap of a point or two can be luck or key errors.
- **Options:** (a) trust any gap; (b) under about 3 points is a tie, keep the faster model; (c) as (b), plus hand-check the values where the two models gave different answers (likely 20 to 40).
- **Picked (c):** the hand-check targets exactly the values that decide the comparison; "on the values where they disagreed, model A was right X times, model B Y times" is stronger than two totals.

## D50. 2026-12-13: Phase 4 narrowed: 8B and 4B Thinking first; no paid models (VR)
- **Problem:** the plan listed size, thinking, 8-bit, a hosted free-tier model and optionally a paid Claude model.
- **Picked:** Qwen3 8B (4-bit, thinking off) first, then the 4B Thinking (already installed, costs only machine time). 8-bit and hosted are parked until those results. No paid models: a learning project with no spend beyond what VR already pays.
- **Why (VR):** size is the change most likely to matter; the thinking run is free to try. VR's prediction (expects little from thinking and 8-bit) is recorded before the runs.

## D49. 2026-12-09: Second category deferred; monitors go through Phase 4 first (VR)
- **Problem (VR):** at the food kickoff, VR asked why food now, with Phases 4 to 7 on monitors still to do. VR's goal when the repo was going public was a **generic engine** any catalog team could use for any category. Open Food Facts was Claude's suggestion, not VR's idea (D46 says "VR" for that pick; corrected here).
- **Options:** (1) full food category now; (2) a one-session smoke test now (about 20 products, 2 or 3 fields), full category later; (3) monitors first, second category later.
- **For now:** catches monitor-only design before later phases build on it; a benchmark on two categories says more. **For later:** learning comes first, and Phases 4 to 7 hold most of the new topics, while a second category mostly repeats Phases 0 to 3; food has unsized problems (answer key built from the input text, barcode lookup returns the answer key, #24 and #25); waiting costs little because the general engine is built.
- **Picked (3):** monitors through Phase 4, possibly Phase 5. The second category is picked and started after that, **before Phase 6**, so the API's "which category" input is designed with two real categories, not quietly assuming monitors (the assumption #1 trap).
- **Category still open.** Food is closer to grocery than general e-commerce (VR). Apparel is closer to typical catalogs but was rejected in D46 for lack of an open dataset with correct answers; if it comes back, finding one is the first job. Variants (size, color) would be new.
- **What carries over:** D48 (English only with a language check; keep `not_applicable`) applies to whichever category comes second.
- **Size of what is left (Claude's estimate, 2026-12-09):** Phase 4 medium, 2 to 3 sessions; Phases 5, 6 and 7 large, 3 to 5 sessions each; about 11 to 16 sessions in all.

## D48. 2026-12-08: Open questions on the spec docs answered (VR)
- **Impact vs undo cost (D47):** keep "impact" as it is; no undo-cost column in the index. Undo cost is already tracked per assumption in `docs/assumptions.md`, and the index is optional polish, not something food needs. Labels on D1 to D47 stay as Claude's first pass; no skim planned.
- **Phase 0 write-up:** not written. Its outputs (requirements, golden set, scorer) are already documents.
- **Non-English text (functional spec gap 1, #3):** options were translate, process as is, or skip. **Picked:** build the food golden set from English-language products only, and add a cheap language check that marks other rows "skipped: not English" and logs them. No translation. Matches the requirement that already says skip and log. Why: Open Food Facts is multilingual, and the choice decides which products enter the golden set, which is costly to undo once built.
- **`not_applicable` (functional spec gap 2):** keep it. Food likely needs it, for example "contains no allergens" (a value) is not the same as "allergens don't apply" (`not_applicable`). Decided per field when VR designs the food fields.
- **Result:** both gaps move from "to decide" to "to build with food".

## D47. 2026-12-08: Docs restructure: requirements, functional spec, numbered decisions (VR asked; Claude picked the names)
- **Problem (VR):** two files called "spec" with no clear difference; decisions too long to scan, with no type, result or importance; no Phase 1 summary; the stack not written down in one place.
- **Options for the spec files:** keep both and add a note; merge them into one; rename each by the question it answers.
- **Picked:** rename. `spec.md` became `docs/requirements.md` (what the engine must produce and how it is scored; kept up to date). `extraction-spec.md` became `docs/phase1-extraction-design.md` (the Phase 1 design as agreed; history, parts changed since). New `docs/functional-spec.md`: behavior as built, constraints, impact areas, requirements vs what is built. Merging was rejected: the Phase 1 design records what was agreed at the time, and rewriting it would lose that.
- **Decisions file:** numbered D1 to D47, oldest first, with an index table (type, impact, status, result). The entries themselves are unchanged. **Impact instead of priority or severity:** severity describes a bug and priority describes work not yet done; for a decision already made, the useful question is how much it changed. Confirmed by VR (D48).
- **Result:** writing the functional spec against the code found two gaps: non-English text is not detected, and the `not_applicable` status is never produced (`docs/functional-spec.md`, section 6).

## D46. 2026-12-08: A general engine: one settings file and one rules file per category (VR)
- **Why:** the engine should enrich any category, not only monitors. VR asked for a settings file instead of monitor knowledge spread through the code.
- **Options for the second category, to prove it:** keyboards (Icecat, but still electronics); apparel (no clearly open dataset with answers); packaged food from Open Food Facts (open license, barcodes, very different fields). **Picked: Open Food Facts** (VR). No model numbers, ingredient text, weights, yes/no labels and lists: a real test of "generic".
- **Built (step 1):** `enrichment/categories/monitors/settings.toml` (fields and their types, words and patterns, prompt wording, scoring tolerances, brand list) and `enrichment/categories/monitors/rules.py` (checks that can't be settings: without stand, aspect ratio, ports, colors, refresh rate vs resolution). The engine picks a category with `ENRICH_CATEGORY` (default `monitors`). Field types written once in `normalize.py`: brand, number, pair, choice, counts, size3d. TOML because Python reads it with no install.
- **Proof monitors did not change:** dev and test replayed before and after from saved answers: every cell identical (4 runs, 400 rows), all 400 prompts identical, answer schema identical, scorer details identical. 154 tests pass.
- **Not generic yet:** the golden set builder (`scripts/build_golden_set.py`) is an Icecat adapter for monitors; Open Food Facts gets its own. The page library matches on model numbers; food matches on barcodes.
- **Next:** VR designs the food fields and rules in plain English; new field types likely needed: yes/no (vegan, organic) and a list (allergens).

## D45. 2026-12-08: Cross-field check, refresh rate vs resolution (VR agreed, from break-it)
- **Problem (break-it):** a sibling row in the page's own format and the same 16:9 shape ("FHD 1920 x 1080 @ 144Hz") next to the only real row made the model take 144 as the refresh rate, published as high, in 3 of 4 runs.
- **Options:** (1) cross-field check: if the refresh rate's quote names pixel numbers and none is the product's resolution, reject the refresh rate; (2) a page stating two different values for one field lowers the level or goes to review.
- **Picked:** (1) now. Precise, and a dual-mode quote ("160Hz at 4K, 320Hz at Full HD") names the product's own resolution, so it passes. (2) stays a candidate to measure on test, since it may hit honest pages (dual mode, overclock, 60Hz over HDMI vs 144Hz over DP).
- **Built:** `names_other_resolution` in `enrichment/checks.py`, applied in `process_row` after all fields (resolution from the same answer).
- **Result:** break-it Dell before and after now caught (refresh rejected, 3 rejected fields, review). Lenovo after still gets through: its quote "Refresh Rate 144Hz" names no resolution, so the check can't see it. That is what option (2) or a model-identity check would cover. Dev replay `dev-rv3-page`: no change (refresh 97.1% accurate, 0 new rejections, review 60).
- **Bigger fix, for later (VR's direction):** extract only from the part of a page that carries the exact model number; a page covering several models goes to review or is split by model first.

## D44. 2026-12-08: A rejected field alone no longer sends a product to review (VR)
- **Rule (VR's words):** a product goes to review if it has more than two rejected fields, or a rejected field plus a medium or low value. One or two rejected fields alone do not. To be looked at again once there is more data to cross-check.
- **Options measured on dev (`dev-rv1-page`):** any rejected field sends it (76 to review, 0 wrong published); 3 or more rejected (51, 2 wrong published: LG 45GX900A-B screen size 45 vs 44.5, iiyama refresh 75 vs 60); never (41, same 2).
- **Why the extra condition:** a rejected field means the model gave a value we couldn't verify, which may mean the whole answer was sloppy, so its other values are shakier. Dev is too small to prove it (8 of the 9 wrong values sit in products with a rejected field, but so do 57 of 100 products). Pairing "rejected" with "medium or low" covers that risk cheaply; it catches the LG. Claude recommended it, VR agreed.
- **Why it is fine to publish with 1 or 2 rejected:** a rejected value was removed, so it can't publish anything wrong; the product goes out with those fields blank.
- **Built:** `review_by_level` in `enrichment/confidence.py` (`REJECTED_LIMIT = 3`). Rejected fields are still listed in `review_reason`, but no longer set `needs_review` in `extract.py` or `page_tier.py`.
- **Dev (`dev-rv2-page`, replay, fuzzy off):** review 76 to 60. 8 of 9 wrong values in review; the one published is iiyama 75 vs 60 Hz (high, page value; likely an Icecat error).
- **Check on test:** do products with a rejected field have more wrong values in their other fields? That decides whether to loosen or tighten this.

## D43. 2026-12-08: Which levels go to review (VR, Phase 3 step 4)
- **Options:** (a) review low and medium in full, since their 95% ranges overlap; (b) review all low, a sample of medium, publish high.
- **Picked:** (b), by VR. Low always goes to a person. A product with a medium value goes to review 20% of the time (`MEDIUM_SAMPLE_PERCENT` in `enrichment/confidence.py`); the rest is published. High is published, with the existing random 10% of unflagged products. A rejected field still sends the product to review (VR: yes).
- **Why:** (a) sent 84 of 100 dev products to review, which leaves little work saved. The overlap comes from small numbers (8 wrong values), not from the levels behaving alike: medium is wrong about 1 in 18, low about 1 in 6. The medium sample is a smoke alarm, not a filter: it measures the error rate of the medium values nobody checks. If the sample's error rate climbs well above the measured 5.5% (say over 10%), review all medium until the cause is found. VR may revisit once there is more data.
- **Sample:** picked from the product ID with its own salt, so a rerun picks the same products and the medium sample is independent of the random 10%.
- **Dev (replay `dev-rv1-page`, no model calls, fuzzy tier off):** review 69 to 76 (21 with a low value, 5 medium sample, 6 random 10%). All 9 wrong dev values land in review. Honest note: the 3 wrong medium values (ViewSonic ports, LG screen size) were caught by a rejected field on the same product, not by the sample. The one wrong high value (iiyama 75 vs 60 Hz) also sits in review only because of a rejected field.
- **Not built:** the alarm itself (tracking the sample's error rate over time). That needs reviewer verdicts, which don't exist yet; Phase 5 (monitoring) is the natural home.

## D42. 2026-12-07: Confidence levels built and measured on dev (Claude, building VR's design)
- **Built:** `enrichment/confidence.py` writes a level into each field's `confidence` column (renamed from `model_confidence`, which was never filled). The text run and the page run both call it. The scorer prints a calibration table: per level, values filled, right, wrong, accuracy and a 95% range (Wilson interval: how far the accuracy could be off with this few values).
- **Bug found while building (fixed):** when the model gave two entries of one port type, the code kept the last one. Lenovo T24v-30 gave USB-A 1 ("1x USB 2.0") and USB-A 3 ("3x USB 3.2 ... downstream"), and we stored 3. Now they are added up (4, right). Side effect: ViewSonic VG2757V-2K DP went from 1 to 2 ("DisplayPort 1 | DisplayPort Out 1"), which is right under our spec (inputs and outputs count) but scored wrong, because Icecat says 1.
- **Rule 5 detection changed from the plan:** "the page has more lines for this port type than the quote covers" flagged almost every spec sheet (USB appears in diagram labels and speed footnotes). Built instead: "the count was added up from two or more of the model's entries". Same intent (VR: the count needed adding up), measurable.
- **Dev calibration (dev-c1-page, replay of dev-p4 answers, fuzzy tier off because Ollama was not running; fuzzy never fills values, so the table is unaffected):**

| Level | Filled | Right | Wrong | Accuracy | 95% range |
|---|---|---|---|---|---|
| high | 287 | 286 | 1 | 99.7% | 98% to 100% |
| medium | 73 | 69 | 4 | 94.5% | 87% to 98% |
| low | 24 | 20 | 4 | 83.3% | 64% to 93% |

  Without brand (always high, 100 values, all right): high 186 of 187. The one wrong high value is iiyama XUB2493HSU refresh rate: the page says 75 Hz, Icecat says 60 (likely Icecat). Both Acers that slipped past review are now low.
- **Read it like this:** the levels rank in the right order (high above medium above low), and high and low do not overlap. Medium and low ranges overlap, so with 8 wrong values we cannot yet say how far apart they are.

## D41. 2026-12-07: Confidence levels, draft design (VR, from the walk-through of the 9 wrong dev values; written up by Claude)
Every filled value gets one level. Empty values (not found, rejected, partial) get none. The first rule that matches wins, checked in this order.

**Low**
1. The exact page was found but says nothing about this field, so the value came from the seller text (AOC U32G4: page silent on resolution, text said "Full HD", real value 4K).
2. The value came from seller text as a name or marketing phrase, not a number: a resolution name (Full HD, FHD, QHD, 4K, UHD) or an "up to" claim (both Acers: "FHD VA display", "up to 4K UHD").

**Medium**
3. The value came from seller text and states a real number or spec word ("2560 x 1440", "144Hz", "IPS"), with no page.
4. Screen size from seller text, at best (marketing rounding: "45-inch" for 44.5, "24 inch" for 23.8).
5. A port count where the page has more lines for that port type than the quote covers, so the count may need adding up (Lenovo T24v-30: quoted "3x USB 3.2", missed "1x USB 2.0").

**High**
6. The value came from the exact manufacturer page, with a quote that states it directly, and none of the above applies.

**Not a rule (VR):** an exact page is not 100%: 4 of the 9 wrong values came from one. The level says "more trustworthy", calibration measures by how much.

**Open points Claude found (VR accepted all of Claude's proposals in brackets, 2026-12-07):**
- Text and page disagree (status `conflict`, page value kept): what level? [medium]
- Fuzzy page matches never fill fields (decision 2026-12-06), so "fuzzy below exact" has nothing to score today. [no rule; revisit only if fuzzy ever fills]
- Ports are scored per port type: one level for the whole ports field, or one per port type? [one for the field, the lowest of its port types]
- Brand is copied from the input, not extracted. [high, fixed]
- Which level goes to review is decided after the calibration table, not now.

## D40. 2026-12-07: Phase 3 confidence uses three coarse levels; growing the golden set parked (VR)
- **Problem:** on dev the pipeline filled 384 values and only 9 were wrong. A fine score (0.87 vs 0.93) can't be checked against 9 errors.
- **Options:** (a) three coarse levels, high / medium / low, and report how uncertain each level's measured accuracy is; (b) grow the golden set with a few hundred more Icecat monitors and their pages first (network, Icecat account, about a day).
- **Picked (VR):** (a) now. (b) parked, to think about later.
- **Why:** (a) works with the data we have and still answers the key question: is "high" right more often than "low"?

## D39. 2026-12-07: Six rules before Phase 3 (VR approved the list; Claude built and measured)
VR reviewed the 10 new wrong values on test and approved items 1 to 6 of the "To do before Phase 3" list.
- **Ports split:** USB-C and USB-A are downstream only; new types `USB-C up`, `USB-B up`, `Thunderbolt`, from Icecat's own fields (answer key rebuilt locally from the saved Icecat files). Thunderbolt is not also USB-C or DP. Prompt p4 adds the types and the downstream rule. Golden set: dev has 5 USB-C up and 5 USB-B up values, no Thunderbolt; test has 10, 5 and 5.
- **Refresh rate range gives its top value** ("48Hz - 120Hz" is 120). A list like "144Hz, 165Hz OC" is not a range.
- **Color quote naming two or more base colors:** nothing filled, status `partial`, review. Covers both "versions on one page" (NEC) and two-tone products.
- **Resolution must fit a stated aspect ratio** (within 5%), else rejected. Claude's choice of guard for item 4: MSI MAG241CR's own datasheet says 1920 x 1080 and 16:9 in its table, and "21:9 3840 x 1600" in a paragraph copied from another model. Option rejected: "a page naming two resolutions goes to review" (pages list many supported modes, too many false alarms).
- **Panel type only IPS, VA, TN or OLED;** anything else left empty, noted, not flagged.
- **Dimensions must be the without-stand row** when the quote holds both rows. The row's label is ignored when reading units ("(in.)" is a label).
- **Found while measuring, fixed in code (Claude):** p4's longer type list made the 4B model list all 10 port types with count 0 and no quote in about 36 dev products; each was "rejected", ports rejections went from 39 to 57 products. Now a 0 with no quote is treated as "not mentioned": never stored as 0 (spec rule 3 still holds), noted, not flagged. Trade-off: in Phase 1 a burst of invented zeros revealed a cut-off prompt; the note keeps that visible. The old test expecting "rejected" was changed.
- **Measured on dev (new answer key, replays unless noted):**

| Run | Prompt | Halluc. | Accuracy | Coverage | Review |
|---|---|---|---|---|---|
| dev-page-f (before) | p3 | 1.3% | 97.0% | 47.6% | 73 |
| dev-r2-page (new code) | p3 | 1.0% | 97.8% | 47.4% | 72 |
| dev-p4b-page (new code, real p4 run, zeros fix replayed) | p4 | 1.0% | 97.9% | 47.2% | 72 |

- **Picked:** p4. Same scores as p3 within noise, and only p4 can report the new port types (dev: USB-B up 1 right; most new-type values not found). Text tier alone: p3 0.9% / 96.0% / 31.2%, p4 0.9% / 96.0% / 31.1%.
- **Not done:** test is not rerun (scored at the end of Phase 3). Review stays at 72 of 100 on dev, mostly ports rejections (49 products): whether a rejected field should send a product to review is the first Phase 3 question.

## D38. 2026-12-07: Ports count every socket, by socket shape (VR) [WITHDRAWN the same day]
- **Withdrawn:** Claude wrote this rule without checking the answer key. The key counts USB sockets downstream only, and so does the 2026-12-06 USB-A decision, so the rule would have marked every monitor with a USB-C upstream port as an error. Icecat already stores upstream USB-C, USB-B upstream and Thunderbolt as separate fields. Replaced by the ports split plan (option A, recommended, VR to confirm), listed in `docs/phase2-results.md` under "To do before Phase 3". VR's reason for wanting the split: Thunderbolt and plain USB-C differ in speed, and an upstream port is a real spec a customer should see. The original entry is kept below for the record.
- **Question:** on test, 5 of the 10 new wrong values were port counts where the page and Icecat disagree: USB-C with or without the upstream port (Lenovo T34WD-40 x2, BenQ RD270Q), Thunderbolt counted as DP or not (Lenovo P32UD-40), AOC "HDMI 3x".
- **Options:** (a) every socket; (b) only sockets a shopper plugs a device into (no upstream); (c) only ports that carry video; (d) follow each manufacturer's own wording.
- **Picked:** (a), every socket, by socket shape. Thunderbolt counts as USB-C. USB-B is not USB-C.
- **Why:** this is a simple project, and (a) is the easiest rule for people and the model to apply the same way. (d) was rejected: manufacturers and Icecat count differently, so the same "2" would mean different things on different products.
- **Later:** split into upstream and downstream so the spec is clearer for customers.
- **Not done yet:** the prompt still says nothing about upstream ports, Thunderbolt or USB-B, and the answer key still has Icecat's counts. Updating the prompt and correcting the key (after checking each page) are carried forward. Test is not rerun for this.

## D37. 2026-12-07: Wrong-product check is part of the scorer (VR)
- **Options:** keep it as a one-off check by hand; or build it into `enrichment/score.py` so every scored run reports it.
- **Picked:** built in. Every run that used library pages now prints "Library page matches: N (own page N, another product's page N)" and lists each wrong one.
- **Own page means:** the page id is the product's id, or both rows in `data/library_urls.csv` point at the same document (one monitor sold under two part codes, like the Lenovo T34WD-40).
- **Why:** it is one of the two numbers that matter most for Phase 2, and the hand-check had 3 false alarms from a parsing slip. A tested check that runs every time is safer than one person remembering to do it.
- **Rescored:** dev-page-f 38 of 38 own page, test-page-a 34 of 34. Same as the hand-check. No model calls, no change to any run.

## D36. 2026-12-07: Fuzzy tier settings, test library method (Claude, delegated by VR)
VR asked Claude to make the remaining Phase 2 calls and finish the phase. Calls made:
- **Fuzzy tier compares the product title with the page head** (first 300 characters), not with the whole page text. **Why:** the head carries the product name; whole pages are long and mostly shared boilerplate, so siblings would score even closer. Labels "search_query:" / "search_document:" as nomic-embed-text expects.
- **Fuzzy runs only when the strict tier found no page** (not for ambiguous or several-models pages, which already go to review).
- **Threshold 0.70, set on dev:** 5 suggestions, 2 right. 0.80 gave 2 suggestions (1 right), 0.65 gave 9 (3 right). Review time is the cost of a wrong suggestion, a missed one costs nothing extra (the product was not filled anyway). Fragile: scores sit in a narrow band.
- **Break-it covers every matched product**, not one: own page removed, strict and fuzzy searched again; must be not found or review.
- **Test library:** URLs built from the brand patterns that worked on dev first, web search only for brands with no pattern and for the Philips leaflet pattern that failed (HTTP 530). Pattern 404s on test were not searched further (Samsung, some Lenovo, ViewSonic, EIZO, AOC), unlike dev where 7 were corrected. So the test library is somewhat thinner than a full search would give; the test score is for the pipeline on this library, not a ceiling. No extra sibling distractors for test: the dev siblings and all dev pages sit in the same pile.
- **Chunking long pages stays parked** (not a Phase 2 done criterion); page errors go to review instead.

## D35. 2026-12-07: Fixes after the dev page-tier error analysis (VR)
- **Screen size = the inch figure the manufacturer writes** (spec sheet), not the rounded box size and not a converted cm figure. A cm figure is converted only when no inch figure is given. **Why:** cm figures are often rounded ("27\" (69cm)" gave 27.2); Icecat stores the spec-sheet inch figure (23.8, 21.5, 31.5), so a box-size rule would have marked 44 of 99 answer-key values wrong. VR first leaned to the box size; changed after seeing the answer key. **Side effect:** the answer key now reads Icecat "54.5 cm (21.4\")" as 21.4 (was 21.5). **Parked idea (VR):** a derived "size class" (23.8 -> 24-inch) as a shopping filter, later.
- **Decimal comma:** "23,8" is read as 23.8 (European pages). A comma followed by 3 digits ("1,000") is a thousands separator and is left alone.
- **Unit from the quote:** dimensions written without a unit take the unit their quote names ("Without Stand (in.): 24.2 x 14.6 x 2.7" is inches). A quote naming two kinds of unit is left alone.
- **Stand positions are with-stand sizes:** "lowest position" and "highest position" rows describe the height-adjustable stand, so a quote containing them plus "head only" is unclear (blank, flagged), like the existing "says both" rule. On dev this touched 2 Lenovo values, both wrong.
- **Several models on one page (VR, option A of 3):** if the page head lists several model codes of one family ("LE1902x, LE2002x, and LE2202x", "v185w / v185ws / w185", "S2419HGF/S2719DGF"), nothing is filled from that page and the product goes to review. Options rejected: (B) fill only fields all models agree on (needs column-by-column table reading, fragile); (C) require the quote to name our model (breaks on tables with the model in a column header). **Why:** HP LE2002x got the LE1902x screen size and resolution from a 4-model guide; VR's earlier rule (variant fields only) would not have caught it. The first detector ("more than one code in the head") flagged 32 of 64 pages, because a PDF head is its whole first page; the list-based detector flags 4 dev products, 1 a false alarm (Lenovo T2224z, two regional part numbers).
- **Page errors go to review:** a page too long for the context window or a timeout now flags the product (it was silent). Chunking long pages is the real fix, parked.
- **Six page-vs-Icecat disagreements are not hand-checked (VR).** They stay counted as wrong; the write-up says the answer key may be wrong for them.

## D34. 2026-12-07: Strict tier finds its page by library search; whole-code name match (VR)
- **Question:** how does the strict tier find a product's page? (a) Lookup by ID: our URL list links each product to one hand-picked page, the identity check only confirms it. (b) Library search: all saved pages sit in one unlabelled pile (golden products plus sibling distractors); for each product, find the pages whose head (HTML title or main heading, PDF first page) carries the model name. One page = match, none = not found, two or more = ambiguous, goes to review.
- **Picked (VR, on Claude's recommendation):** (b) library search. Run (a) first as a baseline, then (b), and compare.
- **Why:** nobody hand-links 100k SKUs to pages, so (a) can't happen at scale. Only (b) lets the sibling pages compete, so only (b) makes the wrong-product match rate (target 0) and the break-it test mean something.
- **Name rules that come with it (VR, on Claude's proposal):**
  - **Whole code:** the model name must not sit inside a longer code. "S2721D" does not match a page titled "S2721DS". Case, spaces and hyphens are still ignored. **Refined (VR, same day):** letters glued in front are allowed, because some page titles glue the series onto the model (EIZO "FlexScanEV2736W"); a digit in front still blocks. The end of the name stays strict, which is where the sibling risk sits. Accepted risk: a longer code that ends in our name, like "XU2717D" for "U2717D".
  - **Generation markers are part of the name:** HP "E24u G5" is matched as "E24u G5", not "E24u" (G4 and G5 are different products).
  - **Region tails are dropped:** LG "34WP65CP-B.AEU" is matched as "34WP65CP-B" (same product, different market). Philips "/00" was already dropped.
- **VR's principle:** no code for one-off cases. A handful of general rules, anything unclear goes to review, and the random 10% review sample shows whether a new kind of error appears at scale.

## D33. 2026-12-07: HP pages with a broken certificate chain stay "not found" (VR)
- **Found:** HP's spec server (h20195.www2.hp.com) sends an HP-internal middle certificate instead of the public DigiCert one that issued its certificate. Python refuses the connection (correctly); the Mac's curl fetches the missing certificate itself and works.
- **Options:** (a) download HP pages with curl; (b) leave them "not found".
- **Picked (VR):** (b). 4 dev products (plus 1 distractor). Written up as a real-world failure: a site's own setup error looks the same to a pipeline as a block.

## D32. 2026-12-06: Guards for with-stand dimensions and upstream USB (VR)
- **Found in the page-tier pilot:** two wrong values with real quotes. Philips dimensions taken from the "Product with stand" row; Dell USB-A counted as 5 from "5 x USB 3.0 ports (1 upstream, 4 downstream)".
- **Picked (VR):** dimensions are without stand only; USB-A counts downstream ports only. **Anything unclear is left blank and flagged for review**, like a conflict.
- **How code applies it (Claude):**
  - Dimensions are kept only if the quote clearly says without stand ("without stand", "w/o stand", "without base", "head only", "monitor only", "panel only"). A quote that says "with stand", says both, or says neither is rejected (value removed, flagged).
  - USB-A: if the quote mentions an upstream port, the count must be the number stated for downstream. A plain count with no up/down wording ("USB HUB x4") is still accepted: in spec sheets that is the downstream count. Claude's call; switch to "plain counts are unclear" if a wrong value ever comes from one.
- **Measured** (replay, same model answers): page tier on the 4 matched products, hallucination 4.5% to **0%**, coverage 77.8% to 73.3%. Phase 1 dev and test: no change.
- **Not done yet:** the prompt still says "inputs and outputs count" for ports and doesn't steer the model to the without-stand row. A prompt change needs a new version and a real run; parked until the library is larger.

## D31. 2026-12-06: Strict match key is the model name, part code optional
- **Found in the library pilot:** the input's model_number is often a retailer or ordering part code (Dell YVNNX, HP 9TY83AA), while manufacturer pages often show only the model name (U2717D).
- **Options:** require the part code on the page; accept the model name alone; require both.
- **Picked (VR):** the model name is the primary key. A page that shows our model name exactly counts as an exact match, even without the part code.
- **Guards (Claude's proposal, same rules as before):** the full model name must match, suffix included (XUB2292HSU-W6 is not XUB2292HSU-B6; Acer "X32 X" is not "X32 X5"). Case, spaces and hyphens are cleaned before comparing. The model name comes from the product title, or from model_number when that is the model name. If a page covers several variants, fields that differ by variant (color, some ports) are not filled from it.
- **Added after VR asked for the downsides** (one name covering regional versions or revisions, short names colliding, pages that mention other models, picking the wrong word from the title): the page must be on the brand's own site, and the model name must appear in the page's title or main heading (for a PDF, its first page), not just anywhere in the text. A part code on the page as well is recorded as an extra-strong match. The wrong-product match rate on the golden set shows whether the risks bite.

## D30. 2026-12-06: Library pages: plain download plus PDF spec sheets; blocked pages are "not found"
- **Found in the pilot:** 3 of 10 sites blocked or stalled plain code (LG, MSI, Acer), 2 were JavaScript shells (Lenovo, Samsung), 3 of 3 PDFs downloaded fine.
- **Options:** (a) save blocked pages by hand; (b) add a headless browser; (c) plain download plus PDF spec sheets, accept "not found" for the rest.
- **Picked (VR, on Claude's recommendation):** (c). Prefer a PDF spec sheet when the brand offers one (Lenovo PSREF has one). Never disguise the client to get past a block.
- **Why:** a block is the site saying no, and headless browsers are often blocked too. VR's original pipeline (search built into the model) also hit many blocked sites, so the pipeline must handle "not found" well rather than fight it. Fewest moving parts first; add a headless browser later only if measured coverage is too low.
- **Pages are fetched once and kept** (`data/library/`, local): reruns use the saved copy, so results are repeatable and sites are not hit again.

## D29. 2026-12-06: Phase 2 design: manufacturer pages only, exact match first, anything not exact goes to review
Decided by VR after the two embedding toys.
- **Reference source.** Options: manufacturer pages only, or retailers too. **Picked:** manufacturer pages and spec sheets only (PDF text can be extracted). **Why:** retailer pages often copy Icecat, our answer key (leakage). **Known:** manufacturers are Icecat's own source, so agreement is expected; the interesting cases are where they differ. Some brands may have no usable page; then the result is "not found".
- **Search order (hybrid search, in order, not in parallel).** 1) Exact model-number search. 2) Only if that finds nothing, embedding search. **Why:** Toy 2 showed embeddings don't treat model numbers as special (the exact query "Dell S2719DGF" scored lower than the vague "Dell 27 inch gaming monitor", and the 24-inch sibling was only 0.09 behind). In order is simpler than parallel and needs no tie-break rule.
- **When a fuzzy match is good enough.** Options: (a) fuzzy finds, code confirms the identity, then fields are filled; (b) fuzzy suggests, a human decides. **Picked:** (b). Any match that is not exact never fills fields automatically; it goes to review as a "possible match". **Why:** a score can't separate the right product from a sibling (Toy 2: right about 0.76, sibling about 0.68).
- **Model-number suffixes** (-W, -B2, -r, region codes). **Picked:** a different suffix is not an exact match; it goes to review. **Why:** suffixes don't always mean color (revisions, regions, part codes), and even color variants have different specs for the color field. Formatting differences that aren't characters of the model number (upper or lower case, spaces, hyphens inside the code) are normalized before comparing (Claude's call; "S2719 DGF" is the same code as "S2719DGF").
- **Priority.** **Picked:** never the wrong product's specs, over more fields filled. **Why (VR):** a wrong spec shown to a customer is worse than a missing one. Same principle as Phase 1.
- **What the reviewer sees for a possible match.** Options: (a) just a link to the page; (b) link plus values pre-extracted by the model, marked unconfirmed. **Picked (VR):** (b). **Why:** business teams won't open each page and retype specs. **Guard against click-to-accept (automation bias), Claude's proposal:** the reviewer first confirms the product identity (our model number shown next to the page's, with the difference highlighted); only then can values be accepted. Each value shows its quote. Rejected identities are logged, so fuzzy suggestion precision stays measurable.
- **Consequence:** automatic coverage gains come only from exact matches. The fuzzy tier's value is measured as **how often its review suggestion is the right product**, not as coverage.

## D28. 2026-12-02: Final Phase 1 prompt is p3
- **Measured on dev (with hand-check corrections applied to the key):** p2 vs p3: hallucination 0.9% vs 0.9%, accuracy 95.8% vs 96.0%, coverage 31.1% vs 31.2%, flagged 47 vs 46. The same 7 wrong values in both.
- **Picked:** p3, because its wording matches the agreed definitions (refresh rate at native resolution, ports in and out) at equal scores.
- **Seen:** the new refresh-rate wording did not change the AOC U32G4 answer (still 320 Hz, Full HD). Ports rejections went up (29 to 39 products): with "inputs and outputs count", the model lists more ports but still without written counts. Both are prompt limits of the 4B model, noted for Phase 4.
- **Then:** the test set was run once with p3 (test-p3-a). No further tuning after that.

## D27. 2026-12-02: An Ollama outage stops the run instead of failing every product
- **Found by VR's break-it test:** Ollama stopped (Ctrl+C) during the p3 dev run. The runner marked the remaining 76 products `error` in about 8 seconds, and resume skips error rows, so they could not be recovered.
- **Picked:** "Ollama not reachable" now stops the whole run with a clear message and writes no error rows. Rerunning the same command resumes. Old outage error rows are redone on resume. Product-level failures (bad answer, context too small, timeout) are still `error` rows and the run continues.
- **Why:** an outage is a problem with the world, not with a product (same rule as retries). One outage must not look like 76 bad products.
- **Tests:** two automated tests replay the break (outage mid-run, then resume; old outage rows retried).

## D26. 2026-12-02: Refresh rate definition, Dell correction, DP Out
- **Refresh rate (VR):** one number: the highest refresh rate at the native resolution, without overclock. Dual-mode monitors give the native-resolution value (AOC U32G4: 160, not 320 at Full HD). Other modes and overclock values stay in the raw text and evidence. Options considered: store both values in the field (not scorable, breaks the one-number format and filters); count overclock (Dell would be 155); a separate "other modes" field (parked, new schema).
- **Dell S2719DGF correction (VR checked Dell's spec page):** Icecat says 60 Hz; correct is 144 Hz (HDMI 2 and DP at 2560x1440; 155 Hz is overclock on DP only; 60 Hz is HDMI 1). Added to `corrections.csv`.
- **Ports (VR):** inputs and outputs both count ("1 x DP 1.4, DP Out" = DP: 2), matching Icecat. **Superseded by D57 (2026-12-13): inputs only; outputs are their own type.**
- **Prompt p3:** refresh rate and ports lines reworded to match. Needs a real dev run.
- **Not changed: the strict port count rule.** Tested by replaying the p2 answers with a looser rule (a named port with no number counts as 1, repeated types added up): ports coverage 3.7% to 10.7%, but ports hallucination 0.7% to 2.6% and accuracy 80% to 76%. A plain "HDMI" mention is often 2 ports, not 1 (5 of the 7 new wrong values). So "DP Out" stays a known miss rather than loosening the rule for all ports.

## D25. 2026-12-02: One-call vs seven-call experiment moves to Phase 4
- **Options:** (a) move to Phase 4; (b) split only ports now, full test in Phase 4; (c) run the full seven-call test now. (Seven, not eight: brand is copied by code.)
- **Picked:** (a). Phase 1 uses one call per product. Done criterion 4 is dropped from Phase 1.
- **Why:** most remaining wrong values are the text's fault or our definitions, which splitting can't fix (p2 fixed none of them). With 9 wrong values out of 884, a gain of 2 or 3 on 100 products would be within noise. It costs about 7 times the model time. In Phase 4 it sits with the other model comparisons, possibly on a larger golden set where a difference can mean something.
- **Origin:** VR's call.

## D24. 2026-12-02: Color-word check and prompt p2 (measured separately)
- **From the error analysis of 12 wrong dev values:** about 4 were the model's fault (3 invented colors, 1 dual-mode resolution), about 5 the text's (marketing rounding, text written for another variant, text vs Icecat disagreement), about 3 our definitions (DP Out, WVA, dual-mode refresh rate). Only the model's share can be fixed by a prompt.
- **Step 1, code only (replay of p1 answers, dev-p1-e):** a color value must name a color, else `rejected`. Color hallucination 3.1% to 0%, overall 1.5% to 1.1%.
- **Step 2, prompt only (real run, dev-p2-a, same code):** p2 tightens color (named colors only), ports (leave out unmentioned types, never 0) and resolution (native, ignore "up to" and other modes).
- **p2 vs dev-p1-e:** overall hallucination 1.1% (same), accuracy 94.4% to 93.8%, coverage 31.6% to 31.1%, rejected 9.4% to 5.6%, ports rejected 66% to 25%, **flagged for review 74 to 47**. The same 9 wrong values in both: the prompt fixed none of them, as the error analysis predicted ("ignore up to" did not work).
- **New p2 side effects:** the model sometimes cuts its quotes short ("2560 x 14"), so a few correct resolutions are rejected; it still gives port count 1 when no number is written.
- **Picked:** keep p2. Same hallucination, slightly lower coverage, but 36% fewer products to review, which is the real cost for a content team.
- **Why two steps:** changing code and prompt together would confound the result (no way to tell which change did what).

## D23. 2026-12-02: Model-code decoding dropped
- **Options:** (a) keep as a test, judge at end of Phase 1; (b) drop; (c) only sizes where Dell's class equals the actual size (27, 25); (d) record the decoded value as a reviewer hint only.
- **Picked:** (b), drop. `decode.py` removed (recoverable from git history).
- **Why:**
  - It gives the marketed size class, not the actual size (24 for 23.8). Under strict scoring that turns an honest `not_found` into a wrong value, against "a wrong value is worse than a missing one".
  - It is inferring from a model-family pattern (spec rule 5).
  - VR's point: custom rule tables per brand and category don't scale to a large catalog, and they break silently (S2240T already broke the Dell rule). Phase 2's outside sources fix missing sizes for every brand at once.
  - (c) would be tuning to the 4 dev Dells. (d) still needs the rule tables, and only helps if reviewers read the hint.
- **Measured before dropping:** 4 Dells in dev. 3 decoded values were used (text silent), all right (27"). For S2240T the text gave the size, so text won and the decoded 22 was only logged as a conflict; on its own it would have been wrong (Icecat 21.5). Replay without decoding (dev-p1-d): screen size coverage 32.3% to 29.3%, hallucination unchanged at 2.0%; overall coverage 32.4% to 32.0%.
- **Side effect:** nothing produces `conflict` in Phase 1 now. Conflicts return in Phase 2 with two real sources.
- **Origin:** VR's call, after weighing the options.

## D22. 2026-12-02: VR approved the build-time calls
- VR reviewed and approved all five calls Claude made alone during the build: typographic look-alikes in the evidence check, "Quad HD" as a resolution name, port counts must be written in the quote, LED/LCD give `not_found`, and the brand-list rule below.
- **Brand not on the brand list:** noted in `review_reason` but not flagged for review. Changes spec v2 ("kept as written and flagged"). **Why:** brand is copied from the seller column, so a reviewer has nothing to check it against in Phase 1. Revisit in Phase 2, when brand is verified from outside sources.

## D21. 2026-12-02: Context guard: a cut prompt is an error, not a quiet answer
- **Found by breaking it on purpose (VR):** with the context limit set to 300, the iiyama call returned a normal-looking answer with no error. Screen size was lost and all 7 ports came back as invented zeros. Only the Ollama server log said `truncated = 1`. The reported prompt token count stayed at the full 475, so it doesn't reveal a cut by itself.
- **Picked:** after every call, if prompt tokens plus answer tokens reach the context limit, raise an error. The product becomes an `error` row and is flagged. Context stays at 8,192 (longest dev prompt about 1,900 tokens).
- **Why:** silent failures are the dangerous kind. Every limit should either be checked or made to fail loudly.

## D20. 2026-12-02: Fixes after the first dev run (dev-p1-a)
Code bugs found by reading the rejected values, fixed before the next run. No prompt change (still p1).
- **LED, LCD, Mini-LED as panel type:** were `rejected`; now `not_found`, as spec v2 already said.
- **"Full-HD" (hyphen) and "Quad HD":** not recognized by the normalizer, so correct values were rejected. Added both. "Quad HD" is a new name in the spec's resolution list (same as QHD).
- **Port count:** code accepted count 1 when the quote gave no number ("HDMI and DisplayPort connectivity"). That's inferring; now the count must be written in the quote, else the entry is rejected (spec rule 10: type without count is `partial`, and the model should leave count empty).
- **Raw answer kept:** each output row now stores the model's full answer (`model_answer`), so later check fixes can be re-applied without rerunning the model (`--answers-from <run-id>`).
- **After dev-p1-b:** panel names "FastIPS" and "In-Plane Switch" were read as `other`; "LED technology" was read as `other` instead of no panel type. Fixed in the normalizer, which also normalizes the answer key. Re-applied to the saved answers as run dev-p1-c.
- **Caution:** these fixes were found by looking at dev set errors, so the dev score is now a bit optimistic. The test set, scored once at the end, is the honest number.
- **Origin:** Claude's calls while building.

## D19. 2026-12-02: Evidence check ignores curly vs straight quotes and dash types
- **Found in the first 3-product run:** the text said `23.8” diagonal` (curly quote), the model quoted `23.8" diagonal` (straight). The quote was rejected as "not in text", though it is.
- **Picked:** treat typographic look-alikes as equal (” “ ″ as ", ’ ‘ as ', long dashes as -, non-breaking space as space). Words and numbers must still match exactly. Changes spec v2's evidence rule, which allowed only spaces and case.
- **Why:** these are the same character to a reader, and models swap them all the time. Keeping them strict would count real quotes as inventions and inflate the rejected rate.
- **Origin:** Claude's call while building (VR asked for the build to be finished first, Q&A after).

## D18. 2026-12-02: Save as you go and resume in Phase 1; network pause in Phase 2
- **Request (VR):** the network is unreliable; a run should pause on a network drop and resume, never losing finished work.
- **Finding:** Phase 1 uses no network. Ollama runs on the Mac (localhost), and input and output are local files.
- **Picked:** Phase 1 writes each product's row as soon as it's done and resumes a stopped run by skipping finished products (spec section 13). The run is kept awake with `caffeinate`. Network pause and wait moves to Phase 2, when hosted models and web pages need the network. Full retries and backoff stay in Phase 5.
- **Why:** the real risk in Phase 1 is a stop (Mac sleeps, crash, Ctrl+C), not the network. Save-as-you-go is cheap and is a first, small taste of idempotency (Phase 5).

## D17. 2026-12-02: Phase 1 done criteria, no target score
- **Picked:** 7 criteria (see `status.md`). No accuracy or coverage target.
- **Why no target:** Phase 1 is a baseline. A target would invite tuning the prompt to the dev set until the number looks good.
- **What success means (VR):** low hallucination matters most. Low coverage is expected, since text-only input states only some fields. Example: 2% hallucination with 30% coverage counts as a success.
- **Hand-check:** 30 products in Phase 1, the other 70 later (about 100 brand pages was too much for one phase).
- **One call vs eight:** build one call per product first; run eight calls (one per field) once as an experiment, since it's about 8 times slower. Pick on measured results.

## D16. 2026-12-02: Extraction logic spec v1 agreed (`docs/phase1-extraction-design.md`)
- **Origin:** VR designed it; Claude reviewed it against spec v2 and found 4 holes. VR agreed with all 4 and asked Claude to decide them.
- **Review flag:** `not_found` alone does not flag a product. **Why:** most products have at least one unstated field (21% have no description), so the flag would be on for nearly everything and mean nothing. A reviewer can't fill what the text doesn't say.
- **Confidence:** not computed in Phase 1; the model is not asked for it either. **Options:** code score from quote found, source and format; or defer. **Why defer:** every value that survives the checks has the same facts, so the score would barely vary. Phase 3 designs it from measured right and wrong answers. The spec v2 `model_confidence` column stays empty (changed from v2, where the model's rating was recorded but not trusted).
- **Conflicts:** in Phase 1 only between a decoded value and a text value. The text wins. **Options:** model returns every mention; code compares decoded vs text; no conflicts at all. **Why:** the simplest version that still exercises the conflict path. Title vs description conflicts would need the model to return every mention; revisit if the error analysis shows they matter.
- **Value check:** besides the quote existing in the text, code checks the value can be read from the quote, or it is `rejected`. **Why:** a real quote with a wrong value ("24-inch" quoted, 27 returned) would otherwise pass.
- **Also settled:** model number is optional (as in v2; VR's draft made it required, which would skip real feeds without one). Decoded is a source, not a status. No retry on a bad answer shape (same answer at temperature 0; retries are Phase 5). Code, not the model, records which column a quote came from. Model-code decoding (Dell only) is a deliberate test exception to the "no inferring" rule.

## D15. 2026-12-01: GitHub repo starts private
- **Options:** push to a public repo now (the 2026-11-27 plan), or private for now.
- **Picked:** private (`github.com/vigneshr07/product-enrichment-engine`). Switch to public later, at the latest for the Phase 7 write-up.
- **Origin:** VR's call.

## D5. 2026-11-27: Public repo, personal notes stay local
- **Options:** private repo with everything in it; public repo with everything; public repo with personal files kept out of git.
- **Picked:** public repo. Code, design decisions and status are public. Personal notes and working instructions are listed in `.gitignore` and stay on the local machine only.
- **Why:** the build and its decisions are worth sharing. Personal details are not. Git history is permanent, so private files must never be committed, not just deleted later.

## D14. 2026-12-01: Phase 1 model is Qwen3 4B Instruct via Ollama
- **Options:** family: Qwen (Alibaba), Llama (Meta), Granite (IBM), DeepSeek small reasoning models. Size: 4B or 8B. Variant: Thinking or Instruct. Precision: Q4_K_M (2.5 GB), Q8_0 (4.3 GB), FP16 (8.1 GB).
- **Picked:** `qwen3:4b-instruct-2507-q4_K_M` (Ollama ID `0edcdef34593`). Qwen3 8B, the Thinking variant and Q8 join in Phase 4.
- **Why Instruct, not Thinking:** the default `qwen3:4b` tag (ID `359d7dd4bcda`) is the Thinking-only model. Its template always opens a `<think>` block, so thinking can't be switched off (`/set nothink` only changes the display). Measured on the iiyama toy prompt: same 4 values, Instruct 10.5 s (353 tokens) vs Thinking 79.2 s (3,478 tokens), at about the same tokens per second. The time difference is all in how many tokens are generated.
- **Why Q4_K_M:** matches the Thinking model's precision, so Thinking vs Instruct changes one thing only. Q8 and FP16 would also fit in memory.
- **Tag lesson:** a tag like `qwen3:4b` can point to a different model later. Record the exact model ID in every run (spec `model` column).
- **Why 4B first:** Phase 1 builds the measurement loop and runs the dev set many times while the prompt is tuned, and 4B is roughly twice as fast. The small model gives an honest floor; Phase 4 measures what 8B buys instead of assuming it. 8B at 4-bit (about 5 GB) also fits, so this is about speed, not memory.
- **Why Qwen:** good reputation for following a strict output format at small sizes, which the spec depends on. Reputation, not measurement, so it is a starting choice only.
- **Thinking:** no thinking in Phase 1 (Instruct variant). Thinking vs Instruct on the full dev set is a Phase 4 test, not assumed.
- **Quantization:** 4-bit fits 16 GB RAM comfortably; full precision 8B (about 16 GB) does not. Q4 vs Q8 accuracy on the golden set is a Phase 4 test, since rounding could hurt exact values.
- **Phase 4 plan (draft, final list set at the start of Phase 4):** Qwen3 4B vs 8B (what size buys, same family), Instruct vs Thinking, Q4 vs Q8, then other families at about 8B (Llama, Granite), and one hosted free-tier model as planned in the project brief. Side test: Ollama vs MLX speed.
- **Changed:** first written (same day) as 8B for Phase 1; switched to 4B to match the Phase 1 plan in `status.md`.

## D13. 2026-12-01: Run models with Ollama (not LM Studio or raw MLX)
- **Options:** Ollama (background service with an API), LM Studio (desktop app), MLX directly (Apple's library, from Python).
- **Picked:** Ollama. It already installed MLX as a dependency.
- **Why:** the pipeline is code calling models, Ollama is built for that, serves embeddings too (Phase 2), and is practice for model serving (Phase 6). One tool per category. Speed differences don't change accuracy, which is what we measure.

## D4. 2026-11-27: Dataset is Open Icecat
- **Options:** Open Icecat (brand-supplied electronics specs, free account, per-product XML) or Open Food Facts (crowd-entered food data, no account, one big download).
- **Picked:** Open Icecat.
- **Why:** answers come from manufacturers, so the golden set is a trustworthy answer key. Open Food Facts answers are often wrong or missing, which would blur whether a miss is the pipeline's fault. Cost: needs an account and per-product fetching.

## D6. 2026-11-28: Category is monitors, 8 scored fields (pending Icecat check)
- **Fields:** brand, screen size (inches), refresh rate (Hz), resolution (width x height), color, panel type (IPS, VA, TN, OLED), ports (counts per type, for example HDMI: 2), dimensions (without stand, W x H x D cm).
- **Dropped:** warranty (depends on country and seller, not the product); additional details (no single right answer; may return later as a generated description scored by an LLM judge).
- **Changed:** "Display technology and type" became panel type only, because the original column mixed panel type, backlight and LCD.
- **Why:** every field must be scorable as right or wrong against the answer key.
- **Icecat check (2026-11-28): passed.** 4 of 5 sample monitors found, all 8 fields present. Icecat names: Display diagonal; Maximum refresh rate; Display resolution; Product colour; Panel type; HDMI / DisplayPorts / USB ... ports quantity; Width / Height / Depth (without stand).
- **Field definitions learned from the check:**
  - Refresh rate means *maximum* refresh rate (Icecat also lists a "native" 60 Hz).
  - Panel type needs a fixed list; brand names like "Rapid IPS" map to IPS.
  - Brand needs normalizing ("DELL" vs "Dell").
- **Identifier lessons:** a regional model code (Samsung ...XXL, India) was not found. Dell U2520D has no GTIN in Icecat, so GTIN-only matching would miss it. BenQ's part code is 9H.LMALE.EBL, not the model name GW2790Q.

## D7. 2026-11-28: Strict UPC/GTIN match moves from Phase 1 to Phase 2
- **Options:** keep the UPC match tier in Phase 1 (original plan), or move it to Phase 2.
- **Picked:** Phase 1 is extraction only (name and description). Phase 2 starts with a strict UPC/GTIN match tier, then adds embedding/RAG matching.
- **Why:** a UPC match needs a reference catalog to look up. Icecat is the answer key, not a source, so Phase 1 has nothing to match against. In Phase 2, strict vs fuzzy matching becomes a measured comparison (coverage vs accuracy).

## D8. 2026-11-28: Golden set input is a plain seller-style feed, same for every phase
- **Options:** (a) short model code only, brand empty; (b) brand-written spec name as the title (rich); (c) rich input in Phase 1, plain input in Phase 2; (d) plain input: brand + series + model name, description, model number, GTIN.
- **Picked:** (d), for all phases.
- **Why:** (a) is harder than any real feed. (b) has most answers in the title, so a high score would mislead; real seller data is often short or wrong. (c) changes input and method at the same time, so Phase 1 and Phase 2 scores couldn't be compared (confounding). With (d), Phase 1 is an honest low baseline, and Phase 2's gain is the measured value of outside lookup.
- **Side effects:** brand scores near 100% (sellers always give it). Seller errors aren't simulated yet; inject them later (Phase 5).
- **Origin:** VR's call at the golden set checkpoint.

## D9. 2026-11-28: Golden set is frozen by an ID list; content stays local
- **Options:** commit the full golden set files; commit nothing; commit only the list of Icecat IDs and their split.
- **Picked:** commit `data/golden/ids.csv` only. Content files (input text, answers) are gitignored.
- **Why:** Icecat's index changes daily, so re-sampling later would quietly give different monitors and make scores across phases incomparable. The ID list freezes the set; the scripts rebuild from it. Content files are Icecat text, and republishing them in a public repo may not be allowed.
- **Catch:** if the content is lost and re-fetched, Icecat may have corrected some answers. Keep a backup of `data/golden/` outside git to freeze the answers too.

## D10. 2026-11-28: Spec v2 agreed
- **Options:** spec draft v1 as written, or v1 plus gaps found in two reviews.
- **Picked:** v2 (see `docs/requirements.md`). Key choices:
  - **Leakage rule:** golden set input is Icecat's short name plus the brand's marketing description. Generated title, generated bullets and SEO text are excluded; brand column left empty.
  - **Hallucination rate is the headline metric.** New `rejected` status counts inventions caught by the evidence check.
  - Not found, not applicable and zero are different values.
  - Golden set: about 200 monitors for Phase 0, grow to 500 later.
  - Two human checks: about 100 products to check Icecat itself (Phase 1); pipeline review of all `needs_review` items plus a random 10%.
  - Phase 0 ends with a working scorer and a dummy baseline (all `not_found` scores 0% coverage, 0% hallucination).
- **Why:** both reviews independently flagged leakage and the need to separate inventions from real gaps.

## D11. 2026-11-28: Screen size is scored strictly, near misses tagged
- **Question:** Icecat says the MSI MAG 245F X24 is 23.8", Amazon says 24" (marketing rounding). Is 24 right?
- **Picked:** wrong. Exact match to the answer key (Icecat) only.
- **Added:** each wrong value also gets an error type: `near miss` (within 0.5 inch) or `wrong`. The accuracy number stays strict; the report shows near misses separately, so rounding doesn't hide real errors.

## D12. 2026-11-28: When sources disagree, pick the higher-trust source and log the conflict (provisional)
- **Options:** (a) pick the higher-trust source automatically; (b) send every conflict to human review.
- **Picked:** (a), plus: record that a conflict happened and the losing value, and lower confidence for that value. No human review by default.
- **Trust order (draft):** manufacturer data (Icecat) > product title > seller spec table. Model number is a tiebreaker (for example "U2520D" points to 25 inch).
- **Why:** (b) doesn't scale to 100k SKUs. Silent picking would hide failures, so conflicts are logged and measurable.
- **Check in Phase 1:** on the golden set, how often is the higher-trust source right when sources conflict? If too low, route conflicts to review.
- **Origin:** toy golden set. Dell U2520D title said 25 inch, spec table said 24.

## D3. 2026-11-27: Use one Claude Code install (desktop app)
- **Options:** also install the terminal version (about 350 MB), or use only the desktop app.
- **Picked:** desktop app only.
- **Why:** it does the same job. Fewest moving parts.

## D2. 2026-11-27: Commit email is the GitHub noreply address
- **Options:** personal email, or GitHub noreply.
- **Picked:** noreply.
- **Why:** the repo is public; noreply keeps the real email out of history while commits still link to the GitHub account.

## D1. 2026-11-27: Install tools with Homebrew
- **Options:** each tool's own installer, or Homebrew.
- **Picked:** Homebrew (uv, Ollama).
- **Why:** one way to install, update and remove everything.
