# Phase 4b results: page coverage (2026-12-14 to 2026-12-15)

**Signed off by VR 2026-12-15.** Criterion 3 field miss accepted (D77); criterion 4's one family page accepted as a known risk (#36). Phase story still to come (rule 13).

Phase 4b asked one question: **if more products get a real spec page, fully automatic and with no wrong-product pages, how much do the numbers move?** Phase 4 had shown that coverage was held down by missing pages, not by the model.

Decisions: `docs/decisions.md` D63 to D76. Plan and done criteria: `docs/phase4b-plan.md`.

## What was built
- Web search (Tavily), two searches per product: brand + model code + "monitor" (D73).
- Downloads in stages: manufacturer first, stop at the first usable page, at most 3 other pages, skip blocked sites (D68, D72).
- Page checks: bot check, search-results page, review or blog (non-manufacturer only), model code in the page head, several models, specs, Icecat copy, short code, sibling (D69, D71, D74).
- Page tier: library page first, else the best 4b page (manufacturer first, then most specs); other-source values capped at medium; a short-code held page as last resort, all values low (D70, D74).
- Small field fixes (D76).

## Results (same scorer, D75: 0-count ports not scored)

| | Dev before (Phase 4) | Dev after | Test before (Phase 4) | **Test after (scored once)** |
|---|---|---|---|---|
| Products with a page | 38 | 81 | 34 | **86** |
| Accuracy | 98.4% | 97.4% | 93.0% | **94.4%** |
| Coverage | 48.5% | 64.7% | 41.4% | **61.9%** |
| Wrong values (halluc.) | 0.7% | 1.4% | 1.3% | **2.3%** |
| High / medium / low accuracy | | 99.4 / 96.0 / 88.9% | 98.7 / 92.2 / 84.6% | **97.5 / 93.8 / 88.1%** |
| Products to review | | 69 | 63 | **79** |

Runs: dev `dev-fix4-page-b` (text `dev-fix4-text`); test `test-4b-pages` (text `test-4b-text`, a replay of `test-p4-text`, so only new pages used the model). Test before: `test-p4-page`, re-scored with today's scorer.

**Read it like this:** pages added about 20 points of coverage on both sets, the lever Phase 4 pointed at. Accuracy held on dev (a tie) and rose 1.4 points on test (also a tie). Wrong values rose about 1 point on both, because more values are filled from shop and spec-database pages. The confidence levels stay in order on test, so "low" still means "check this".

**Note added 2026-12-15 (D78):** the averages above include brand, which is always right. Without it, test after is 93.6% accuracy and 56.4% coverage. These runs were also made before the confidence cap fix: 12 test products had port counts from other sites marked high.

## Confidence and rejections on test (added 2026-12-15, VR asked)

| Level | Before: values, accuracy | After: values, right / wrong, accuracy |
|---|---|---|
| High | 223, 98.7% | 276, 269 / 7, 97.5% |
| Medium | 77, 92.2% | 178, 167 / 11, 93.8% |
| Low | 26, 84.6% | 42, 37 / 5, 88.1% |

Medium more than doubled because values from shop and spec-database pages are capped at medium (D64, D70). 2 of the 7 high wrongs are likely answer-key errors (Philips 229C4QHSW color, HP 727pk color).

| Rejected by code checks | Brand | Size | Refresh | Resolution | Color | Panel | Ports | Dimensions | Overall |
|---|---|---|---|---|---|---|---|---|---|
| Before | 0% | 6.0% | 6.5% | 4.0% | 21.6% | 1.3% | 22.5% | 19.5% | 10.2% |
| After | 0% | 5.0% | 4.3% | 6.0% | 22.7% | 1.3% | 24.0% | **44.8%** | 13.5% |

Dimensions rejections more than doubled: the new pages state dimensions, but 46 of 87 test products had them rejected (dev 42 of 84). The output does not record why a value was rejected. A look at 3 cases shows three causes: width, height and depth on separate lines ("sin base" rows), a height range ("371.5 (501.5)"), and with-stand figures. Biggest coverage lever left for the next phase.

## Test pages: where the values came from

| Page used | Products | Right | Wrong |
|---|---|---|---|
| Library (manufacturer, Phase 2) | 34 | 186 | 7 |
| 4b manufacturer | 17 | 85 | 5 |
| 4b other site | 33 | 167 | 10 |
| 4b held, last resort (low) | 2 | 11 | 1 |
| No page (text only) | 14 | 24 | 0 |

## The 23 wrong test values, hand-checked
- **Wrong-product pages: 0.** Every 4b page behind a wrong value names our model in its head.
- **1 family page (known risk #36):** Acer VG271U P (ours, 144 Hz) matched a manual for the whole VG271U family; refresh read as 170 Hz, at medium.
- **Bad data on the right product's page:** Nilox NXM344KD11 Amazon page says "Native Resolution 2560x1440" next to "UWQHD" (3440x1440).
- **Possible answer-key errors (not changed; test is scored once):** Fujitsu P24-8 WE "WHITE" in its own name, key says grey; HP 727pk, HP's own page says Black, key says silver.
- **Rounding (D62 strict):** Samsung C32F391 31.5 vs 32 inch; Dell U3425WE 34.0 vs 34.1.
- The rest are port counts (DP, HDMI, USB) and colors, as on dev.

## Done criteria (from `docs/phase4b-plan.md`)
1. Page share on dev at least 48: **met** (81 of 100).
2. Coverage on dev reported: **met** (48.5% to 64.7%).
3. Dev hallucination at most 1.5% overall and no field above 3%; accuracy within 3 points of 97.9%: **overall met (1.4%), accuracy met (97.4%); per field NOT met:** color 4.1%, refresh rate 3.5%. Accepted by VR (D77): not fixed after test; causes known (shop-page colors, family-page refresh rates); carried to the next phase.
4. Wrong-product matches 0 on dev and test: **library met, 4b 1 page.** Library break-it (own page removed, search again): 0 of 71 filled from another page (dev 37, test 34). The old test passes by design for 4b pages (each belongs to one product's own search), so every 4b page in use was audited instead: 92 pages, 52 show our part code or barcode, 40 read by hand. **1 wrong-product page:** the Acer VG271U family manual used for our VG271U P (test): 4 fields filled, 3 right (shared across the family), refresh 170 vs 144 wrong, flagged as a conflict and sent to review. 2 borderline, all values right: Acer B247Y on productchart (no series named, specs match ours), Lenovo T2224z on Currys (part code 60F5MAT6UK vs ours 60CBMAT6UK, same model name).
5. Test scored once, compared with Phases 3 and 4, levels in order: **met.**
6. Products to review reported with the reason for the rise: test 63 to 79, because shop and spec-database values are capped at medium and held pages are low.
7. Decisions logged, predictions recorded, write-up: **met**; the 2-minute story is still to come.
