# Phase 2 results: reference library, strict tier, fuzzy tier (2026-12-07)

Phase 2 asked one question: **if the pipeline can read the manufacturer's own page, how much more can it fill, and does it start filling the wrong product?**

Detail, runs and error lists: `docs/library-pilot.md`. Decisions: `docs/decisions.md` (2026-12-06 and 2026-12-07).

## What was built
- **Reference library** (`enrichment/library_fetch.py`, `data/library_urls.csv`, `data/library_status.csv`): one manufacturer page or spec sheet per golden product, downloaded once with an honest client name, 2 s apart, never getting around a block. Plus 22 sibling pages as distractors. All pages sit in one unlabelled pile.
- **Strict tier** (`enrichment/library.py`, `enrichment/page_tier.py`): library search by model name as a whole code in the page head. One page = match, none = not found, several = review. The page text goes through the Phase 1 checks (quote first, quote on the page, value readable from the quote). Page beats text; a disagreement is a flagged `conflict`.
- **Guards** added after the dev error analysis: spec-sheet inch size, decimal comma, unit from the quote, stand positions count as with-stand, pages listing several models fill nothing, page errors go to review.
- **Fuzzy tier** (`enrichment/fuzzy.py`): embedding search (nomic-embed-text, numpy) of the title against page heads when the strict tier finds nothing. A "possible match" goes to review and never fills fields.
- **Break-it** (`enrichment/break_it.py`).

## Library
| | Found | Blocked | Not found |
|---|---|---|---|
| Dev (100) | 52 | 32 | 16 |
| Test (100) | 43 | 24 | 33 |
| Siblings (22) | 12 | | |

Blocked means Acer (timeouts), LG (403), Fujitsu (401) and MSI (403). Not found means JavaScript-only pages (Samsung, ASUS), wrong pattern URLs, HP's broken certificate chain (left as is, decisions 2026-12-07), and products with no page anywhere. The test library is thinner because pattern 404s were not searched again.

## Scores (overall = average of the 8 fields)
| | Dev text only | Dev with pages | **Test text only** | **Test with pages** |
|---|---|---|---|---|
| Run | dev-p3-fix2 | dev-page-f | test-p3-fix2 | test-page-a |
| Coverage | 31.2% | 47.7% | 30.5% | **42.3%** |
| Hallucination | 1.0% | 1.3% | 1.1% | **2.0%** |
| Accuracy | 95.5% | 97.0% | 90.9% | **90.4%** |
| Rejected (flagged) | 5.9% | 10.0% | 5.4% | 10.2% |
| Products to review | | 73 | | 69 |

Test scored once, at the end, with no changes after (done criterion 7). The answer-key screen size rule changed on 2026-12-07, so test text-only is 1.1% / 90.9%, not the Phase 1 sign-off's 1.2% / 90.4%.

**Read it like this:** on unseen products, pages add about 12 points of coverage (30.5% to 42.3%) and cost about 1 point of hallucination (1.1% to 2.0%). On dev the guards brought hallucination back to text-only level. On test they did not, because test showed new kinds of error (below). That is the dev/test gap: dev is tuned on, so it is optimistic.

## The two numbers that matter most
- **Wrong-product page matches: 0 on dev, 0 on test** (target 0). On test, Lenovo T34WD-40 is in the golden set twice under two regional part codes. Both have the same PDF, the library keeps one copy, so one of them matched the other's file. Same model, so this is correct. The scorer now runs this check on every run (`enrichment/score.py`, `page_matches`): dev-page-f 38 of 38 own page, test-page-a 34 of 34.
- **Break-it: 0 of 38.** With each matched dev product's own page removed, 21 became not found, 17 went to review, and none was filled from another page.

## Fuzzy tier: precision
| | Suggestions | Right | Precision |
|---|---|---|---|
| Dev (threshold set here) | 5 | 2 | 40% |
| Test | 11 | 2 | **18%** |

Embeddings find pages that **look similar**, and the most similar page is usually a sibling. The threshold picked on dev did not carry over to test. The fuzzy tier is useful only as a hint for a reviewer; letting it fill fields would have been wrong most of the time. That backs the 2026-12-06 decision to keep it review-only.

## New wrong values on test (10, none from a wrong-product match)
- **Page vs answer key or definition, 5:** USB-C counted with or without the upstream/power port (Lenovo T34WD-40 x2, BenQ RD270Q); Thunderbolt with DisplayPort Alt Mode counted as DP or not (Lenovo P32UD-40); AOC page says "HDMI 3x", key says 2.
- **Rule gaps, 2:** refresh rate range "48Hz - 120Hz" read as 48 (should take the top of a range); NEC dimensions quote holds both rows ("... 374.5 x 213.9; Without stand: ... 53.3") and the model took the first. The guard checks that the quote says "without stand", not that the value comes from that row. It's the same class of error as the Lenovo stand positions on dev, a new shape.
- **Variant inside the right page, 2:** NEC page lists black and white versions, the model took black (the product is white); MSI MAG241CR got "3840 x 1600" from its own datasheet (likely another product mentioned in the file, not checked).
- **Model misread, 1:** "178° wide-view angle" read as a panel type.

## Done criteria (agreed 2026-12-06)
1. Library for the 200 golden monitors plus siblings, fetched once, frozen locally: **met** (dev 52 found, test 43 found, 22 siblings).
2. Strict tier, exact model match, suffix strict, tested: **met**.
3. Fuzzy tier, nomic-embed-text, numpy, review only: **met**.
4. Extraction from the matched page with the Phase 1 checks, conflict flagged, page wins: **met**.
5. Dev scored per field against the baseline, wrong-product rate, fuzzy precision: **met**.
6. Break-it: **met** (0 of 38).
7. Test scored once plus a write-up: **met** (this file).

## Open items carried forward
Agreed with VR on 2026-12-07, after reviewing the 10 new wrong values on test.

### To do before Phase 3
1. **Ports split (option A, recommended; VR to confirm when we start).** Replace the one ports field's USB types with the types Icecat already stores: USB-C downstream, USB-C upstream, USB-B upstream, USB-A downstream, Thunderbolt (plus HDMI, DP, VGA, DVI, Audio). Touches the answer-key builder, prompt, port rules, scorer and tests, then a dev rerun. About half a day. Why first: ports cause 45 of the 69 test products sent to review, and Phase 3 calibrates per field, so the definition must be settled first. The new types are sparse in Icecat (USB-C upstream 16 of 260 products, USB-B upstream 14, Thunderbolt 5), so they will be scored on few products.
2. **Refresh rate range: take the top value.** "48Hz - 120Hz" is 120, not 48. Small change in `normalize.py`.
3. **Color variant on the page (the 2026-12-06 rule, not built).** If the color quote names two base colors (NEC: black and white versions), fill nothing and send to review.
4. **MSI MAG241CR datasheet check.** Open the file and find where "3840 x 1600" came from (likely another model in a comparison table). Then decide a guard, for example a resolution whose shape does not fit the product goes to review.
5. **Panel type must be one of IPS, VA, TN, OLED.** Anything else ("178° wide-view angle") is left empty, not "other". Note: LED, LCD and QLED describe the backlight or a color layer, not the panel type.
6. **Dimensions from the without-stand row** (not discussed on the call; same kind of rule gap as item 2). When a quote holds both rows, take the numbers after "without stand".

### Later
- Chunking long pages (5 dev pages too long for the 8,192-token context; they now go to review).
- Definition for VR: multi-color products.
- Fuzzy threshold is fragile (18% on test). Options: brand filter, or drop fuzzy and use only strict plus review.
- A size class facet (23.8 to "24-inch") as a shopping filter, VR's idea.
- Hand-check the 6 dev and 5 test page-vs-key disagreements; Icecat may be wrong.
- Review rule: should a rejected field send the whole product to review? (54 of the 69 test review products have one.) Phase 3 question.
