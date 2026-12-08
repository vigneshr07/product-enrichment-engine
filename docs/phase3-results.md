# Phase 3 results: confidence levels, calibration, review rule (2026-12-08)

Phase 3 asked one question: **can the pipeline say how sure it is about each value, and does that match how often it is actually right?** Then: which products should a person look at?

Decisions: `docs/decisions.md` (2026-12-07 and 2026-12-08). Assumptions checked here: `docs/assumptions.md` (#18, #19).

## What was built
- **Confidence levels** (`enrichment/confidence.py`): every filled value gets high, medium or low, from things code can check. Designed from the 9 wrong dev values. Three coarse levels, because 9 errors can't support a finer score.
  - low: seller text when the exact page was found but said nothing on the field; a name or marketing phrase ("Full HD", "up to 4K")
  - medium: other seller text (a real number); a page value that disagrees with the seller text; a port count added up from several lines
  - high: a value stated directly on the exact manufacturer page; brand
- **Calibration table** in the scorer: per level, values filled, right, wrong, accuracy and a 95% range (Wilson interval).
- **Review rule:** low always goes to a person; a product with a medium value is sampled 20% of the time; high is published. A rejected field sends the product only with 3 or more rejected, or alongside a medium or low value. Plus conflicts, partials, page problems and a random 10% of the rest.
- **Break-it and a fix:** a sibling model's spec row pasted into a page published a wrong refresh rate as high (3 of 4 runs). Cross-field check added: a refresh rate whose quote names a different resolution is rejected (catches 2 of the 3).
- **Side step, a general engine:** monitor knowledge moved into `enrichment/categories/monitors/` (settings file and rules file). Replays identical before and after.
- **Assumptions log** (`docs/assumptions.md`) and a calibration toy (`toys/calibration_toy.py`).

## Runs
- Dev: `dev-final-page` (replay of the p4 answers through the final code, fuzzy tier on).
- Test: `test-p4-text` and `test-p4-page`, a fresh run with prompt p4 on the local model (the saved test answers were from p3, before the ports split). **Scored once, at the end, nothing changed after.**

## Calibration: the main result
| Level | Dev: right / filled | Dev accuracy | **Test: right / filled** | **Test accuracy** | Test 95% range | Prediction (before scoring) |
|---|---|---|---|---|---|---|
| high | 286 / 287 | 99.7% | 220 / 223 | **98.7%** | 96% to 100% | 95% to 98% |
| medium | 69 / 73 | 94.5% | 71 / 77 | **92.2%** | 84% to 96% | 90% to 94% |
| low | 20 / 24 | 83.3% | 22 / 26 | **84.6%** | 66% to 94% | about 80% |

**Read it like this:** the order holds on products the rules were never tuned on: high is right more often than medium, medium more often than low. High dropped only 1 point from dev to test. Medium and low still overlap in their 95% ranges: with 10 wrong values between them on test, we can't yet say how far apart they really are. A high value is about as safe as a value gets here; low values are wrong about 1 time in 6.

## Scores (overall = average of the 8 fields)
| | Phase 2 test (p3) | **Phase 3 test, text only (p4)** | **Phase 3 test, with pages (p4)** | Phase 3 dev, with pages |
|---|---|---|---|---|
| Coverage | 42.3% | 30.5% | **41.3%** | 47.2% |
| Hallucination | 2.0% | 0.9% | **1.2%** | 1.0% |
| Accuracy | 90.4% | 91.7% | **93.0%** | 97.9% |
| Rejected (flagged) | 10.2% | 4.8% | 10.1% | 9.6% |
| Wrong-product page matches | 0 | | **0 of 34** | 0 of 38 |

The rules added since Phase 2 (ports split, range top value, two-color quotes, aspect ratio, panel list, without-stand row, refresh vs resolution) cut test hallucination from 2.0% to 1.2% (prediction: 1% to 2%) at a cost of 1 point of coverage.

## Review
| | Dev | Test | Prediction |
|---|---|---|---|
| Products sent to review | 63 of 100 | **63 of 100** | about 70 |
| Wrong values that went to review | 8 of 9 | **12 of 13** | |
| Wrong values published | 1 | **1** | |

Main reasons on test (a product can have several): rejected field plus a medium or low value 28, low value 21, 3 or more rejected fields 11, possible page match 11, partial 9, medium sample 5.

**Published wrong value on test:** Philips 257E7QDSB dimensions. The manufacturer page says "Product without stand (mm): 577 x 346 x 49", the answer key says 557. Either the page or Icecat has a typo; not checked. On dev the one published wrong value is also a page-vs-key disagreement (iiyama 75 vs 60 Hz).

## Wrong values on test, by level (13)
- **High (3), all page vs answer key:** AOC AG276QSG2 HDMI (page "HDMI 3x", key 2, known since Phase 2); Philips 245P2EB resolution (page in Chinese says 1920 x 1200, key 1920 x 1080); Philips 257E7QDSB dimensions (above). None is an invented value. Two of the three went to review anyway.
- **Medium (6):** port counts from pages and seller text (4), screen size 34.0 vs 34.1 (near miss, seller text), color "white" from the product name vs key grey.
- **Low (4):** ultrawide monitors whose seller text gives a name instead of pixels (expected 3440 x 1440, got 2560 x 1440 and 3840 x 2160), a 4K name for a 1440p monitor, and a color name with no base color. All four went to review, as designed.

## The open question: does a rejected field mean a sloppy product? (assumption #19)
Wrong rate of the **other** filled values in a product:

| | Dev | Test |
|---|---|---|
| Products with a rejected field | 7 of 244 (2.9%) | 9 of 177 (5.1%) |
| Products without | 2 of 40 (5.0%) | 4 of 49 (8.2%) |

**No sign of it.** Products with a rejected field are not more often wrong elsewhere; if anything less. Caveat: the two groups differ in more than one way. Products without a rejected field mostly have thin text and few filled values, and the numbers are small. So the 2026-12-08 decision (1 or 2 rejected fields alone don't send a product to review) is supported, not proven.

## New findings for later
- **A manufacturer page in Chinese** (Philips 245P2EB). The English-only assumption (#3) assumed the input text; a page can break it too.
- **Ultrawide names** in seller text ("WQHD" or "4K" on a 3440 x 1440 monitor) are the most common low-level error. The level catches them, the mapping can't.
- **Page vs answer key** disagreements are now the main source of wrong high values on both sets (dev 1, test 3). Hand-checking them would tell whether accuracy is really lower than the key says, or higher.

## Done criteria (no formal list was agreed at the start of Phase 3; proposed at the end and signed off by VR 2026-12-08)
1. Confidence levels designed by VR from the dev errors, built, tested: **met**.
2. Calibration table in the scorer, levels checked against measured accuracy on dev: **met**.
3. Review rule decided by VR from the levels, measured on dev: **met**.
4. Break-it on the most confidently wrong values, with a fix: **met** (sibling row; cross-field check).
5. Test scored once, levels hold in order on test: **met**.
6. Write-up: **met** (this file).

Not part of the criteria: VR's Phase 3 readings and the calibration toy exercises (planned for 2026-12-09).
