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
