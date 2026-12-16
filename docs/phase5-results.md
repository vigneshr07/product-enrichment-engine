# Phase 5 results: validation (D79)

## Round A, as built (run 2026-12-16, short titles)

Run log: `data/validation/run_2026-12-16.log` (local). 87 credits (monitors 13, headphones 18, t-shirts 32, bookcases 24). About 20 minutes. Page identity graded by Claude from the page title and address (D87); value grading not done yet.

### Control: 10 golden test monitors (D86), scored against the answer key
| | 4b, same 10 | Round A |
|---|---|---|
| Accuracy (without brand) | 92.2% | 92.9% |
| Coverage (without brand) | 59.2% | 55.6% |
| Products with a page | 10 | 8 (Philips 229C4QHSW: none; Samsung M70F: page error, also empty in 4b) |

A tie at this size: the new runner (D82 search, D83 download) works on the home category. The failures below belong to the categories, not the runner.

### The 30 new products: where each one ended
| Outcome | Headphones | T-shirts | Bookcases | Total |
|---|---|---|---|---|
| Right page | 4 (H1, H2, H3, H4) | 0 | 5 (B1, B3, B6, B8, B10) | **9** |
| Wrong product accepted | 1 (H8: Evolve2 65 Flex) | 0 | 3 (B2: KALLAX with doors; B4: HON 10500 series; B7: a generic VASAGLE 5-tier shelf) | **4** |
| Candidates, but no usable page | 1 (H5) | 2 (T1, T2) | 1 (B5) | **4** |
| No candidates (no code in the results) | 4 (H6, H7, H9, H10) | 8 (T3 to T10) | 1 (B9) | **13** |

- **Biggest loss: the code filter, 13 of 30** (assumption #43). All 8 t-shirts without a numeric code, and every product without a code, never reached a download.
- **Wrong products: 4, two of them out unseen at high confidence.** H8 (jabra.com, a Flex spec sheet matched on the family code "Evolve2") and B7 (vasagleb2b.com, counted as VASAGLE's own site, matched on "5-Tier"). A brand-site page was trusted as the right product without checking the model. B4 and B2 went to review.
- **Shelf counts as codes (#43) let wrong pages in:** B4 and B7 matched on "5-Shelf" / "5-Tier".
- D79's test ("at least half get the right page, no wrong product's values out unseen") is for Round B, but Round A already fails both parts outside monitors: 9 of 30, and 2 out unseen.

## Round B, the matcher (D90, run 2026-12-16)

Run log: `data/validation/run_b_2026-12-16.log` (local). 46 credits (long titles only; the short-title run reused Round A's saved searches). Page identity graded by Claude from the saved page (title, model, size, colour) (D87). Value grading: only the wrong pages so far.

### Control: 10 golden test monitors, scored against the answer key
| | 4b, same 10 | Round A | Round B |
|---|---|---|---|
| Accuracy (without brand) | 92.2% | 92.9% | 97.9% |
| Coverage (without brand) | 59.2% | 55.6% | 53.1% |
| Right values / wrong values | 42 / 4 | | 40 / 1 |

Two fewer right values, three fewer wrong ones. Precision first, so not worse than 4b. Two pages to watch: HP 24uh used a forum thread on HP's community site (counted as brand site), Samsung M70F used the 43-inch M7 page.

### The 30 new products: page identity
| Outcome | Short titles (Round A searches) | Long seller titles (new searches) |
|---|---|---|
| Right page | **26** (all 10 headphones; T1 to T6, T8; B1 to B4, B6 to B10) | **22** (H1 to H8, H10; T1, T2, T3, T5, T7, T8; B1, B3, B4, B6, B7, B9, B10), plus 2 unsure (T9 "Responsa-T", T10 "Script T-Shirt") |
| Wrong page | 3 (T7: long-sleeve Housemark; T10: long-sleeve camo tee; B5: Sauder collection page) | 4 (H9: Bose comparison article; T6: a non-Club Nike tee; B2: KALLAX with doors; B5: collection page) |
| No page | 1 (T9) | 2 (T4, B8) |
| Wrong values out unseen | **3** (B5: width, height, depth read from the shop's size filter, 18", medium, no review) | **0** (every wrong page went to review) |

- **Round A to Round B: right pages 9 to 26 on the same searches.** The matcher, not the titles, made the gain. Round A's 13 products lost at the code filter all found a page.
- **Long titles did not beat short ones (22 vs 26).** Not a clean test: the short run had more results per product (Round A also ran loose and official-site searches, up to 80 results), and its pages were cached. Long titles found new wrong pages (H9 article, T6, B2 with doors).
- **D79 test:** at least 15 of 30, passed by both. No wrong values out unseen: failed by the short run (B5), passed by the long run. Monitors not worse than 4b: passed.
- **The hole: listing pages.** A brand-site collection page lists many products and has the full name in it, so it scores 1.0 and its filter labels look like specs. Same family: comparison articles (H9 long) and forum threads (HP 24uh).
- **Bias note:** Claude picked the 30 products, wrote the titles, labeled the pass-mark pages and graded these results. No one checked the grades (assumption #48).

### The 30 products: values, against VR's answer key (2026-12-16)

Key: `validation/labels/answer_key_30_filled.xlsx` (VR, from the web; "unknown" where no source states a field), as CSV in `answer_key_30.csv`. Scorer: `validation/score_round_b.py`. Rules set before scoring: choices must match; numbers right within 1% or half a unit, near miss within 5%. Coverage = right / fields the key knows. Brand not counted.

| | Short titles | Long titles | Monitors, Round B (for scale) |
|---|---|---|---|
| Right / near miss / wrong | 77 / 3 / 9 | 92 / 2 / 9 | 40 / 0 / 1 |
| Accuracy | 87% | 89% | 98% |
| Coverage | 53% | 63% | 53% |
| High confidence: right / wrong | 32 / 0 | 24 / 5 (all in review) | 11 / 0 |
| Wrong values out unseen | 3 (B5, wrong page) | 2 (H1, H7, right page) | |

By category (long titles): headphones 92% accurate, 77% coverage; t-shirts 93%, 58%; bookcases 82%, 56%.

Why each wrong value happened (evidence checked):
1. **Inch fractions misread:** "34-1/2 in." read as 2 in (B4 width 5.1, depth 20.3; both runs).
2. **Listing and article pages:** B5 size filter (3 values); H9 battery 28 h taken from another product in a comparison article.
3. **Pick-largest only sees the model's answer:** H1 evidence says 30 h with ANC, 40 h without; the model returned "30 hours", so 30 went out (unseen).
4. **Choice words in the wrong order:** "Classic fit for loose comfort" became relaxed because "loose" is checked before "classic fit" (T1, both runs).
5. **Size strings:** "77x147 cm" gave width 147 (B2, low confidence).
6. **Rule gap:** H7 page states 375 g with cable only; the key has 270 g without (out unseen).
7. **Sources disagree:** B8 width 71.1 vs 78.1 cm (different shop pages), not counted as a tool bug.

Blanks: about 20 per run where the chosen page seems to state the value (rough text search), so the tool missed it; 24 to 34 where the page lacks it. T-shirt pages often state no fit or neckline; the tool never writes "no" for noise cancelling, because pages rarely say it.

**Rescored with VR's second key, "manufacturer verified"** (`answer_key_30_manufacturer_verified.xlsx`, now the source of `answer_key_30.csv`). Six values changed: B1 shelves 6 to 5, B10 sizes (brand's 23.6 x 72.5 x 11.7 in), T7 fabric weight to unknown, T9 183 to 186. Results barely moved: short titles 85% accurate / 53% coverage, long titles 88% / 63%; same wrong values and causes, B10 width and depth now near misses (the shop page rounded to 24 x 12 in). Six rows cite a home or collection page as source (B4, B5, B7, B8, B9, T10) with the same values as the first key, so those are not yet checked against a product page.

## Where every value is lost (Round B, real titles, all 4 categories, 2026-12-16)

229 values exist (the key or the Icecat answer key knows them; ports count once per type).

| Where the value ended | Headphones | T-shirts | Bookcases | Monitors | All | Share |
|---|---|---|---|---|---|---|
| Right | 36 | 28 | 27 | 40 | **131** | 57% |
| Wrong or near miss | 3 | 2 | 7 | 1 | 13 | 6% |
| **Found right, thrown out by our own checks** | 0 | 3 | 12 | 15 | **30** | 13% |
| Thrown out rightly (no real value: prompt echoed, "glossy" as a colour) | 0 | 9 | 0 | 5 | 14 | 6% |
| Model missed it (page had it, rough search) | 1 | 1 | 0 | 9 | 11 | 5% |
| "No" never filled (noise cancelling) | 6 | 0 | 0 | 0 | 6 | 3% |
| Page lacked it | 1 | 2 | 0 | 7 | 10 | 4% |
| No page found | 0 | 2 | 4 | 8 | 14 | 6% |

Ceiling with fixes: checks fixed about 70%; plus "no" values 73%; plus model misses 78%; plus a page for every product about 84%. The rest (24 values) needs more sources per product.

## All findings, one list (nothing dropped)

**Page finding**
1. Listing, article and forum pages pass the matcher (B5 collection page, H9 comparison article, HP 24uh forum). 4 wrong values (long), 3 out unseen (short).
2. Amazon page name misread: section labels ("style, item, materials, care") taken as the name, precision 0.05. Lost T4; T9 passed at 0.552.
3. Blocking: Amazon and Walmart pages come back empty (T4, B8). Domain scorecard per category parked by VR.
4. Variant pages chosen: KALLAX with doors (B2), a non-Club Nike tee (T6). Both went to review.
5. No page for 2 monitors (Nilox, LG): 8 values.

**Our checks throw out right values (30)**
6. Quote finder is strict on spaces: page `3/8 ")`, model `3/8")` (B2, B3: 4 sizes).
7. Unit check: a unit in the label ("Display Panel Size (inch) : 23.8", "(Zoll) 27.0"), no unit ("Screen Size (Class) 43"), unit words ("centimetres", "60W"), "gm/m²", commas in numbers ("1,920×1,080"), non-English words ("ブラック") (monitors 15, bookcases 5, t-shirts 1).
8. Counting phrases: "1 fixed shelf and 4 adjustable shelves" = 5, "4x2 cubes" = 8 (3).
9. Synonym: "retail fit" = regular (T2).

**Wrong values from our own normalizing**
10. Inch fractions: "34-1/2 in." read as 2 in (B4: 2).
11. Pick-largest only sees the model's answer (H1: 30 h out, 40 h on the page).
12. Choice word order: "Classic fit for loose comfort" became relaxed (T1).
13. "77x147 cm" gave width 147 (B2, short titles).
14. Rule gap: weight with cable taken when only that is stated (H7).

**Extraction**
15. "No" values are never filled: pages rarely say "no noise cancelling" (6).
16. The model misses values the page has (11, mostly monitor sizes and ports).
17. With nothing on the page, the model quotes our own option list ("regular, slim, relaxed ... or oversized"); the quote check catches it (T4, T5).

**Process**
18. Review load: 31 of 40 products, mostly triggered by rejected fields, so findings 6 to 9 also cut review.
19. Answer key: 6 rows cite a home or collection page (B4, B5, B7, B8, B9, T10).
21. Matcher bug: the near-copy penalty treats our own code without its ending ("27MP48HQ" for 27MP48HQ-P) as a sibling and halves the score; the exact prad.de spec sheet for the LG monitor fell to 0.5. Also the messy Nilox input title: spec words ("curvo", "2dp", "1ms") count as name words, recall 0.26.
20. Test discipline: findings 7 and 16 for monitors come from the 10 test monitors. Fixes must be general and confirmed on dev monitor pages first (D86, D88).

## D92 fixes, before and after (offline, same pages, cached model answers, 2026-12-16)

Baseline = offline rerun with all switches off (`round_b_base_*`); fix = all 16 switches on (`round_b_fix_*`). Same saved searches and pages, no credits. These are the products the fixes were built from, so this shows the fixes work, not that they generalize; the fresh products do that.

| | Accuracy before → after | Coverage before → after | Rejected | Review / publish (after) | Wrong out unseen |
|---|---|---|---|---|---|
| Headphones | 92% → 100% | 77% → 77% | 0 → 0 | 4 / 6 | 2 → 0 |
| T-shirts | 92% → 97% | 49% → 64% | 13 → 9 | 9 / 1 | 0 → 0 |
| Bookcases | 81% → 98% | 50% → 78% | 12 → 0 | 5 / 5 | 0 → 0 |
| Monitors | 98% → 96% | 47% → 56% | 21 → 17 | 10 / 0 | 0 → 0 |
| **All** | **91% → 97%** | **54% → 67%** | **46 → 26** | **28 / 12** | **2 → 0** |

- Pages changed for 5 products: H9 article and B5 collection page now rejected (no page instead of a wrong one); T4 Hanes Amazon page now passes (1.0); LG prad.de spec sheet now passes (1.0); HP 24uh forum replaced by a Newegg brochure (0.675).
- Monitors' one new "wrong" is 31.5 vs the key's 32 (the page says "31,5 Zoll"; the key has the size class): a near miss, not a reading error.
- Fix 15 ("no") never fired: H5 and H7 pages scored under 0.8, and H3's brand page mentions noise cancelling somewhere. Headphones coverage stays at 77%.
- The baseline itself is lower than the online Round B (54% vs 57%): offline, sites blocked earlier are skipped from the start.

## Which model reads the pages: 4B vs 8B vs Gemma 12B (finding 16, offline, all fixes on)

Same 40 products, same saved pages, all 16 fixes on; only the model changes.

| | Qwen 4B (current) | Qwen 8B | Gemma 3 12B |
|---|---|---|---|
| Accuracy | **97%** (153/157) | 96% (144/150) | 94% (145/155) |
| Coverage | **67%** (153/229) | 63% | 63% |
| Rejected by our checks | **26** | 47 | 31 |
| Products to review | **28** | 32 | 31 |
| Wrong values out unseen | **0** | 1 | 0 |
| Seconds per product (median) | **11** | 24 | 40 |

- Only one category where a bigger model helps: t-shirts, Gemma 68% coverage vs 64%.
- The bigger models' new wrong values: material "metal" for wood shelves on a steel frame (8B: B7 out unseen, B10; Gemma: B10), battery 50 h for 60 (H10, both), Gemma's B3 width 228.6 and height 500.4 cm (low, sent to review).
- Same as Phase 4 (D58): a bigger model fills more values our checks must throw out, and is 2 to 4 times slower. The 4B stays. Finding 16 (values the model misses) is not solved by model size.

## Fresh rerun: 45 new products, all fixes on (D92, run 2026-12-16)
45 products VR picked (monitors, headphones, bookshelves 10 each; apparel 10; furniture 5), real seller titles, no descriptions. Field lists for apparel and furniture written before any page was seen (D94). Scored against VR's key for all 75 (D95) with `validation/score_fresh.py` (numbers within 0.5 or 1%, choices exact, monitor sizes within 1 cm per side, ports per type; key "unknown" left out: 7 of 276 values). Run in two passes (search and save, then offline with the word counts in place); the final numbers are pass 2 after the offline fix below (tag `fresh2`). Cost: 80 Tavily credits (1 for the one-product test), 585 of 1,000 now used. Qwen 4B.

| Category | Accuracy | Coverage (target 95%) | Filled | Rejected | Products with a page | To review | Wrong out unseen |
|---|---|---|---|---|---|---|---|
| Headphones | 100% (36/36) | **78%** (36/46) | 36/50 | 4 | 10 of 10 | 4 | 0 |
| Monitors | 92% (65/71) | **62%** (65/105) | 47/70 | 8 | 9 of 10 | 9 | 0 |
| Apparel | 96% (26/27) | **52%** (26/50) | 27/50 | 6 | 8 of 10 | 5 | 0 |
| Furniture | 45% (5/11) | **20%** (5/25) | 11/25 | 0 | 4 of 5 | 2 | 4 |
| Bookshelves | 35% (6/17) | **12%** (6/50) | 17/50 | 6 | 3 of 10 | 6 | 2 |
| **All** | **85%** (138/162) | **50%** (138/276) | 138/245 | 24 | 34 of 45 | 26 | **6** |

Confidence of filled values: high 27, medium 96, low 15. Pass 1 (online, before the word counts) gave 82% / 48%, the same picture. VR's guess (voice call, unprompted): furniture coverage 30 to 35%; result 20%.

**Where the 139 missing or wrong values go**

| Category | Right | Blank, no page | Blank, page found | Rejected (safe) | Wrong |
|---|---|---|---|---|---|
| Monitors | 65 | 9 | 14 | 11 | 6 |
| Headphones | 36 | 0 | 6 | 4 | 0 |
| Bookshelves | 6 | 27 | 0 | 6 | 11 |
| Apparel | 25 | 10 | 7 | 6 | 2 |
| Furniture | 5 | 5 | 9 | 0 | 6 |
| **All** | **137** | **51** | **36** | **27** | **25** |

- **No page is the biggest loss (51).** 11 products had no usable page: 7 of 10 bookshelves (Crate & Barrel, West Elm, Pottery Barn, Walker Edison, ClosetMaid, Safco, Argos), Sunspel and Reiss, Loaf, ViewSonic. Brand sites that refuse bots (429, 403) and brand sites the name rule does not recognise (assumption #51) both feed this.
- **Wrong-product pages (new failure):** two bookshelves took a Gumtree classified ad for a different item (John Lewis Calia, Laura Ashley Garrat), and the Knoll table took a collection page with a 78-inch table. All went to review, but the pass mark let a classified ad through.
- **Sizes read from the title:** "76\" bookcase" and "70\"" became the width (they are heights), "12-Inch" the width; NB1's width went out unseen.
- **Wrong variant on the brand's own page (4 of the 6 unseen, settled in D100):** Herman Miller's spec page lists Aeron sizes A, B and C; the tool read Size A for our Size B (width, height, depth). Steelcase's page lists Leap finishes; the tool took "polished aluminum frame and base" for our black chair. Both are tool errors. The key's Aeron width was wrong (27 in; Size B is 28.3 in) and is fixed; the Barbour fit is "Regular" on Barbour's page (key fixed from slim), so the tool was right there. Scores above are after these fixes (apparel was 93% / 50%).
- **Monitors:** all 6 wrong values are port counts (Apple page for a newer Thunderbolt 5 model, HP and Alienware counts), all sent to review.
- **Headphones** behave like the old 30: 100% accurate, 78% coverage, every product with a page.

**Offline flaw found and fixed (validation/round_b.py, 2026-12-16):** in offline mode a page that was never saved was checked before "site blocked earlier", so blocked brand sites used up the 5 download tries and saved pages further down were never read (Skullcandy: 5 unsaved skullcandy.com pages, the saved quill.com page never reached). Fixed by checking the block first. The D92 offline numbers had the same flaw; rerun on the old 30 and 10 test monitors with it fixed (tag `regress2`, 0 credits):

| | Before the fix (`fix`) | After (`regress2`) |
|---|---|---|
| Accuracy | 97% (153/157) | 96% (158/165) |
| Coverage | 67% (153/229) | 69% (158/229) |
| Wrong out unseen | 0 | **2** |

T-shirts coverage 64% to 74%; bookcases accuracy 98% to 91%: B7 now reaches a page for a different VASAGLE model (LLS109B01, score 1.0) and its width and depth go out unseen. Headphones and monitors unchanged.

**Against the 95% target (D91):** no category reaches it. Electronics come closest (headphones 78%, monitors 62%); furniture and bookshelves are far off, mostly for lack of a page. Whether Phase 5 is complete is VR's call.

## Verdict per phase: what carried into Phase 5 (done criterion 3, 2026-12-16)
Checked against what the Phase 5 runner (`validation/round_b.py`) actually imports.

| Phase | Built | Used in Phase 5 | Not useful outside monitors |
|---|---|---|---|
| 0 | Spec, golden set, scorer, leakage rule | The method: answer key kept apart, dev vs test, score once; the scorer's rules became the Phase 5 graders; 10 golden monitors as a control | The Icecat golden set builder (monitors only); "hallucination rate" as headline (Phase 5 uses coverage of known values) |
| 1 | Extraction from text: one prompt, quote check, normalizer, statuses, save and resume, replay | **All of it, as is** (`extract.process_row`, `run`, `llm`) | Text alone adds little when input is a bare title |
| 2 | Manufacturer page library, strict code match, embedding (fuzzy) match | The polite downloader and PDF reading; "a block is final" (D30) | **The library itself** (only the 200 golden monitors), **strict code matching** (lost 13 of 30 in Round A, #43), **embedding match** (not used) |
| 3 | Confidence levels, review rule, one settings file per category (D46) | **All of it** (`confidence`); the settings file is what let 5 new categories run from a field list | Calibration was not re-checked on the new categories |
| 4 | Model benchmark, LLM judge, Promptfoo | The model choice (4B) held again (D93) | **LLM judge** (broke, D55) and **Promptfoo**: learning only |
| 4b | Web search, page checks, staged downloads | Tavily search with the type word, bot-check and block skipping, review and search-page rejection, page reading (`page_search`, `page_checks`, `page_tier`) | **Model-code identity check** and **"5 measurements" check** (#43, #44), both replaced by the matching score (D90); reading golden files (#42) |

**What went wrong, in one line:** the parts that **check values** (quotes, normalizer, confidence, review) carried over unchanged; the parts that **find the product** were built around monitor model codes and monitor pages, and had to be replaced. Phase 5 added the replacement (`enrichment/matching.py`, D90).

## Confidence levels on the fresh 45 (calibration, 2026-12-16)
How often each level's values are right, against VR's key (`fresh2`, saved grades, no new run). Monitors in Phase 3 test for comparison.

| Level | Fresh 45 | 95% range | Monitors, Phase 3 test |
|---|---|---|---|
| High | 91% (30/33) | 76% to 97% | 98.7% |
| Medium | 82% (94/114) | 74% to 88% | 92.2% |
| Low | 93% (14/15) | 70% to 99% | 84.6% |

- **The order does not hold** on the new categories (low above medium), though the samples are small and the ranges overlap.
- **All 3 wrong "high" values are the Aeron read from the wrong size** on Herman Miller's own page: "brand site, strong match" earns high even when the variant is wrong. High is 100% in apparel, headphones and monitors.
- **Medium carries most errors:** bookshelves 5 of 15 right (wrong-product pages, sizes from titles), furniture 4 of 7.
- **Per category:** high is 100% in monitors (17/17), headphones (8/8) and apparel (5/5), 0/3 in furniture (the Aeron). Medium: headphones 25/25, apparel 21/22, monitors 39/45, furniture 4/7, bookshelves 5/15.

**Why products went to review (fresh 45, as reported in Phase 3):** 26 to review, 19 published.

| Main reason (rule order) | Products | With a wrong value |
|---|---|---|
| A low value | 13 | 4 |
| Rejected fields (3 or more, or one plus a medium or low value) | 6 | 2 |
| Conflict or partial field | 1 | 1 |
| Medium 20% sample | 4 | 2 |
| Random 10% of the rest | 2 (NH3, NA6) | 0 |
| **Published** | 19 | **4** (NB1, NB7, NF1, NF2: 6 wrong values) |

9 of the 13 products with a wrong value went to review. The two samples worked as built (picked from the product id, so a rerun picks the same products) but are too small at 45 products to catch the rest; they measure error rates at scale.
