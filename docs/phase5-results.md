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
