# Assumptions

Things the project takes as true without having proved them. Each one is cheap to make and can be expensive to undo, so they are written down and checked on purpose.

**How this file is used**
- At the start of each phase, read the list. For each assumption the phase depends on, ask: does it still hold, and what would it cost if it didn't?
- A new assumption is added the moment it is made, with how costly it would be to undo.
- An assumption is never deleted. When it breaks or is checked, its status changes and the decision that followed is linked.

**Why this file exists:** the engine was built for monitors only, and nobody wrote down "only monitors will ever matter". It surfaced by chance, when the repo was about to go public, and cost a refactor (decisions 2026-12-08). Listed on day one, it would have been a design choice made on purpose.

**Cost to undo:** low (a setting or one function), medium (one module, or a rerun), high (touches the design, many files, or the golden set).

## Scope and product

| # | Assumption | Made | Cost | Status |
|---|---|---|---|---|
| 1 | One category is enough; the code can be monitor-specific | Phase 0 | high | **Broke** 2026-12-08: the engine must be general. Monitor knowledge moved to `enrichment/categories/monitors/`. Second category: deferred until after Phase 4 or 5, category open (D49). |
| 2 | The field types (number, pair, choice, counts, 3D size) cover other categories | 2026-12-08 | medium | **To check** with food: yes/no and list types are likely missing. |
| 3 | Input is English text: a title and a description, no images | Phase 0 | high | **Partly broke** on test (2026-12-08): a manufacturer page was in Chinese (Philips 245P2EB). Open Food Facts is multilingual: decide what to do with non-English rows and pages. Not enforced today: the engine doesn't detect non-English input (`docs/functional-spec.md`, gap 1). Decided (D48): food golden set English only, other rows skipped by a language check. |
| 4 | Most input has no barcode, so matching relies on model numbers | Phase 0 | medium | Holds for monitors. **Flips for food**: barcodes are on almost every product, and model numbers don't exist. |
| 5 | 8 fields per category is the right size | Phase 0 | low | Holds. |
| 24 | The answer key is independent of the input text | Phase 0 | high | Holds for Icecat monitors. **To check** for any second category: Open Food Facts computes some fields (allergens) from the ingredients text, so scoring against them grades the input against itself. Raised 2026-12-08. |
| 25 | The reference source for matching is separate from the answer key | Phase 2 | high | Holds for monitors (manufacturer pages vs Icecat). **To check**: a barcode lookup in Open Food Facts returns the answer key itself, so a perfect score would mean nothing. Raised 2026-12-08. |

## Data and measurement

| # | Assumption | Made | Cost | Status |
|---|---|---|---|---|
| 6 | The answer key (Icecat) is right | Phase 0 | high | **Partly broke**: hand-checks found errors (Dell refresh rate, iiyama, ports). Corrections file added. The key's own error rate is not measured, so accuracy has a floor we can't see. |
| 7 | 200 products (100 dev, 100 test) are enough to measure with | Phase 0 | high | **Strained** in Phase 3: 9 wrong values on dev can't separate medium from low. Growing the golden set is parked. Phase 4: for model comparisons, gaps under about 3 points count as a tie and disagreements are hand-checked (D51). |
| 27 | An LLM judge can stand in for a person when grading | Phase 4 | medium | **Broke** 2026-12-14 (D55): Gemma 3 12B, blind A/B labels, agreed with VR on 12 of 32 disagreement values (38%). It mostly sided with the extraction model's literal reading ("up to 4K", "45-inch", "DisplayPort Out", page order of dimensions) and ignored the field definitions, so it shares the extractors' blind spots. Not usable as a stand-in at this size and prompt. |
| 8 | Scoring test once per phase keeps it unbiased | Phase 0 | medium | **Wears out** over phases: decisions slowly adapt to test. A fresh holdout is needed before Phase 8. |
| 9 | Icecat text generated from spec fields is the only leak to exclude | Phase 0 | high | Holds so far (leakage rule in the spec). |
| 10 | The manufacturer's page is the most trusted source | Phase 2 | medium | **Weakened** by break-it 2026-12-08: a page can carry another model's spec row, and high confidence trusted it. Cross-field check added; model-scoped extraction parked. **Still unmeasured** (raised 2026-12-13): when the text and page tiers disagree, the page wins and the conflict is logged, but how often the page is actually right was never checked (D12's Phase 1 check was not run). To check: hand-check or LLM-judge the logged conflicts. |
| 11 | Pages are fetched once and don't change | Phase 2 | low | Holds for a frozen library. Live search (Phase 7 and 8) breaks it. |
| 12 | A page fits in the model's context (8,192 tokens) | Phase 2 | medium | **Partly broke**: 5 dev pages are too long and go to review. Chunking parked. |
| 29 | The input's `model_number` is the model code | Phase 0 (never written down) | medium | **Often false** (raised 2026-12-13): it is frequently a part or SKU code (BenQ 9H.LCGLB.QPL, Acer UM.KX1EE.F01). Matching still works because the model name is taken from the title. Matters for Phase 4b name-matching fixes. |
| 31 | Acer's timeouts mean a slow or overloaded site, not a deliberate bot block | Phase 4b | medium | **Broke** 2026-12-14 (Acer probe via the sitemap step): even robots.txt and sitemap.xml time out. curl with our honest client name connects and finishes the secure handshake with Acer's server (Akamai, 2.21.9.237), then the server drops the request without answering (HTTP/2 INTERNAL_ERROR). That is a filter on non-browser clients, not a slow site or a region wall, so a VPN would not change it. Acer's own site is off-limits under D30, including through a headless browser (passing the filter by looking like a browser is a disguise). Acer products can still get a page from other sources (D64): spec PDFs on other hosts, regional distributors, retailers. |
| 32 | A name variant (iiyama -1 vs -W1, Philips 241B4LPCB vs 241B4LPC, EIZO -BK) has the same specs except perhaps color | Phase 4b | high | Partly checked 2026-12-15: sibling check (D67) over the 72 library pages flagged 1, iiyama E1908WS-1 page for our E1908WS-B1: the same monitor, the page lists three colors (black, white, silver), so only color is at risk. 0 real siblings found among the 72. Other patterns still to check. |
| 33 | Dev and test fail to get pages for the same reasons | Phase 4b | medium | **Already doubtful:** 404s are 2 on dev but 20 on test (test URLs never searched again, D36). Expect the two sets to move differently. |
| 35 | A page that downloads with HTTP 200 is the real page, and a page our code can't find in is the wrong product | Phase 4b (never written down) | low | **Broke** 2026-12-15 (saved pages, no downloads): 34 of 180 "not our product" pages are bot checks or empty, all 15 from displayspecifications.com say "Verify you are human" with status 200. They are blocks (D30): **fixed by D72** (counted as "blocked: bot check", site skipped). Also found: the page-head code match ignores spaces and hyphens but not dots, so part codes like UM.JX2EE.P04 never match a page head (2 products lost). |
| 36 | A page whose head names our model code (5 characters or more) is our product | Phase 4b (never written down) | low | **Broke once, accepted as a known risk** 2026-12-15 (D71): Acer uses "B247Y" in two series (B7 and Vero); a review of the Vero passed every check. No rule: the cheapest one costs 1 right page and fits one example. Safety net: other-source values capped at medium. Watch for it on test. **Seen again on test 2026-12-15:** Acer VG271U P (ours, 144 Hz) matched a Czech manual for the whole VG271U family; 1 refresh value wrong (170 Hz, at medium, flagged as a conflict and sent to review). Break-it audit of all 92 pages in use: this is the only wrong-product page; accepted at 4b sign-off (VR). |
| 37 | A brand plus a model code is a specific enough search query | Phase 4b (D69 loose search, never written down) | low | **Broke** 2026-12-15 (VR asked): codes mean other things outside electronics. "Fujitsu L17-7" found Liverpool postcode pages (L17 7); the short-code rule held them. 0 of 90 loose queries and 26 of 278 first queries had the word "monitor" (the first ones carry the part code, so they are specific). Of 240 loose-only candidates: 14 usable, 39 not our product. Fixed by D73: the category word is in both queries. |
| 34 | A non-manufacturer page whose text differs from Icecat's is not an Icecat copy | Phase 4b (D64) | high | To check: a copy test on every non-manufacturer page before it is used. Wrong would leak the answer key into the score (#9). |

## Model and pipeline

| # | Assumption | Made | Cost | Status |
|---|---|---|---|---|
| 13 | One model call for all fields is as good as one call per field | Phase 1 | medium | **To check** in Phase 4. |
| 14 | At temperature 0 the same prompt gives the same answer, so saved answers can be replayed | Phase 1 | medium | Holds; every rule change is measured by replay. |
| 15 | A small local model (4B) is good enough | Phase 1 | medium | **To check** in Phase 4 (8B and 4B Thinking first; D50). |
| 26 | Prompt p4 is fair to every model | Phase 4 | high | **Leans to the 4B Instruct** (tuned on its dev mistakes). Accepted as a caveat (D52). |
| 28 | Coverage is limited by the model, so a better model fills more fields | Phase 4 (never written down) | high | **Broke** 2026-12-13: coverage is limited by the page library. With a usable manufacturer page about 69% of dev fields are filled (56% on test), without one about 25%, and only 38 of 100 dev (34 of 100 test) products get one. Four models on the same 20 dev products all landed at 54% to 55% coverage. A "coverage ceiling estimate" was noted on 2026-12-06 and never done. Next: raise page coverage before comparing models again; the model decision waits. |
| 30 | With a page, a bigger model fills more fields, so more pages would let models differ | Phase 4b (never written down) | medium | **Does not hold** (checked 2026-12-14 on saved runs, no new calls): on the 38 dev products with a page, 4B 74.7% coverage and 98.2% accuracy, 8B 72.6% and 96.6%; on the 9 page products of the 20-product runs all four models land at 78.7% to 80.5%. All within the 3-point tie rule (D51). Without a page all sit at 27% to 29%. More pages lift every model about equally. |
| 16 | A quote found word for word in the source means the value is supported | Phase 0 | high | Holds for invention. Does not catch a real quote about the wrong product (sibling rows). |
| 17 | Product name is more trustworthy than description | Phase 0 | low | Provisional; the conflict log was meant to measure it. |

## Confidence and review

| # | Assumption | Made | Cost | Status |
|---|---|---|---|---|
| 18 | Rules drawn from the 9 dev errors generalize | Phase 3 | medium | **Holds** on test (2026-12-08): high 98.7%, medium 92.2%, low 84.6%, order kept (`docs/phase3-results.md`). Medium and low ranges still overlap. |
| 19 | One or two rejected fields don't make the rest of a product shaky | 2026-12-08 | medium | **Holds, not proven** (test 2026-12-08): products with a rejected field were wrong in 5.1% of other values, products without in 8.2%. Groups differ in more than one way; small numbers. |
| 20 | A 20% sample of medium values works as a smoke alarm | 2026-12-08 | low | Unproven: the alarm needs reviewer verdicts, which don't exist yet (Phase 6). |

## Engineering

| # | Assumption | Made | Cost | Status |
|---|---|---|---|---|
| 21 | CSV files are enough storage; no database | Phase 1 | medium | Holds at this size. No history of a product's values over time. Phase 6. |
| 22 | One machine, one product at a time | Phase 1 | low | Holds (about 8 s per product). |
| 23 | The repo stays private, so working notes can live in committed docs | 2026-12-01 | medium | **Broke** 2026-12-08: going public meant moving learning notes out of `status.md` and `decisions.md`. |
| 38 | A product is enriched once; a rerun is a new run with its own file | Phase 1 (never written down; raised at the Phase 5 kickoff, 2026-12-15) | medium | **To check** in Phase 6: there is no single "current value" for a SKU anywhere, so "conflicting updates on the same SKU" has nowhere to happen yet. |
| 39 | The input feed is a clean CSV from one source (our golden set builder) | Phase 0 (never written down; raised 2026-12-15) | low | **To check** in Phase 6: the only bad rows ever seen are the ones `check_rows` skips (no ID, duplicate ID). A real supplier feed has more kinds; a planted bad feed is needed to test it. |
| 40 | Failures are rare enough to leave to a rerun by hand | Phase 1 (never written down; raised 2026-12-15) | low | **To check** in Phase 6: final runs show 0 product errors, but only because data is local and frozen. Live search (Phase 4b) saw timeouts and blocks; 10 page errors (7 test, 3 dev) fall back to text without a retry. |
| 41 | Hardening leaves accuracy and coverage unchanged | Phase 5 kickoff (2026-12-15) | medium | **To check**: holds for storage, retries and monitoring (proved by a replay with 0 differences). Not for the long-page fix, which is meant to move coverage (about 3 points on test, estimated from saved runs). |
| 42 | The web steps only need to run on the golden products | Phase 4b (never written down; found in the review, 2026-12-15) | high | **Broke** 2026-12-15: page search, page checks and the page tier read the golden files, and the page check needs the answer key. A tool needs them on any product. Claude's miss. Phase 5 tests them outside the golden set (D79). |
| 43 | A code in the title is enough to find and recognize a product | Phase 2 (D31, for monitors; never questioned for other categories) | high | **Doubtful** 2026-12-15: holds for monitors. Of 12 made-up titles from other categories, 5 gave a good code, 4 a misleading one (`128GB`), 3 none. **To check** in Phase 5. **Measured on the 30 Phase 5 products 2026-12-16 (before the run):** the code reader finds a real code for 8 (H1 to H5, IKEA sizes, B4), a family code only for H8 ("Evolve2"), a shelf count as the only code for 6 bookcases ("5-Shelf", "5-Tier": any brand's 5-shelf unit would pass), and no code for 14 (H6, H7, H9, H10, all 10 t-shirts, B9). Plain-number codes (Gildan 5000, Hanes 5180) are dropped. Expected to fail in Round A. |
| 44 | A real product page shows at least 5 measurements | Phase 4b (D65, meant to be general) | medium | **Doubtful** 2026-12-15: a normal t-shirt page has 1. **To check** in Phase 5. |
| 45 | A new category needs hand-written patterns and rules | Phase 3 (D46) | medium | **Doubtful** 2026-12-15: with only a field list, five of seven monitor fields stay at 94% or more on dev (the prompt was still the tuned one). **To check** in Phase 5. |
| 46 | The brand's own site lets us download its pages | Phase 4b (D64, manufacturer first; never written down) | medium | **Broke** 2026-12-16: all 7 Sony sites answered 403 to the H1 rerun (D82). A block is final (D30), so for such brands the best page is a retailer or spec site. Count how many of the 27 brands block us in Round A. |
| 47 | Big retailers (Best Buy, B&H, Amazon) block our downloads too | Phase 5 (VR, 2026-12-16, D85; VR "sure") | low | **To check** in Round A: count blocks per site. Untested: in H1 neither Best Buy nor B&H was downloaded. |
| 48 | Claude's grades of the Phase 5 values are as good as a person's | Phase 5 (D87, 2026-12-16) | medium | **To check** before the grades are used: Claude built and tuned the pipeline, so it may grade its own output too kindly. Check proposed, waits for VR. |
| 49 | A product title already names its type (shirt, pants, chair, sofa), so apparel and furniture searches need no type word | Phase 5 (D94, Claude, 2026-12-16; added late, the same day) | low | **To check** in the fresh rerun: if pages of other product types get chosen for these 15 products, add a type word per category. |
| 50 | A USB-C port that takes video from the computer or charges it is the upstream port ("USB-C up") | Phase 5 (D95, Claude, 2026-12-16; added late) | low | **Open:** USB-C direction is a definition still open since Phase 4 (status carry-overs, with D57). Used only to convert VR's port lists for the 10 fresh monitors; the least sure is the Dell U2723QE (2 USB-C read as both upstream). |
| 51 | A brand's own site has the brand's name as its site name (D82, no typed brand list) | Phase 4b / Phase 5 (D82) | medium | **Doubtful** 2026-12-16: 6 of the 45 fresh brands fail it (Crate & Barrel at crateandbarrel.com, Argos Home at argos.co.uk, Beats at beatsbydre.com, Grado at gradolabs.com, Safco at safcoproducts.com, Alienware at dell.com); their pages rank as "other". Also see #46: dickies.com answered 429 in the one-product test. |
