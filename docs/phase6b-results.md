# Phase 6b clean test: results (2026-12-27)

Plan, sign-off, guesses and how the test was run: `docs/phase6b-plan.md`, "The clean test" onward. 40 products: 30 that nobody has worked on and 10 held-out test monitors. Key: 201 graded values (monitors 86; the 30 new products 115 after a blind second pass). Tags `clean2A`, `clean2B`, `clean2C`, `clean2G`. Under 3 points is a tie (D51).

## Headline
| Run | All 40: coverage | Accuracy | Monitors (86) | The 30 new products (115) | Wrong values out unseen |
|---|---|---|---|---|---|
| A: fixed pipeline, Phase 6 rules | 42% (85 of 201) | 89% (85 of 95) | 41% (35) | 43% (50) | 1 |
| B: fixed pipeline, today's rules | 54% (109) | 87% (109 of 125) | 67% (58) | 44% (51) | 4 |
| C: B plus a third party's copies (test only) | 58% (117) | 87% (117 of 135) | 67% (58) | 51% (59) | 4 |

**The agent, on 25 products** (the first 5 of each category; the credits did not cover all 40), against run C on the same 25, 126 graded values:

| Run | Coverage | Accuracy | Wrong values out unseen |
|---|---|---|---|
| C, fixed pipeline | 51% (64) | 83% (64 of 77) | 2 |
| G, agent with C's rules | 64% (81) | 83% (81 of 98) | 3 |

## What it says
1. **Today's rules against Phase 6 rules: +12 points overall, all of it on monitors** (35 to 58 right values). On the 30 new products it is 50 to 51: a tie. The 6b fixes carry over to products with a model number and do not carry over to the other four categories. They also let in 6 new wrong values.
2. **A third party's copies: +4 points overall, +7 points on the 30 new products** (51 to 59), no right value lost, 2 new wrong values. Six of the 8 gained values are bookcases. 31 of 90 copies judged were read; 12 of those 31 came from sites that refuse us, 13 from sites left alone after a wall or an empty page, 6 from failed downloads. Five products have copies as their only usable pages.
3. **The agent beats the fixed pipeline this time: +13 points on the same 25 products** (64 to 81), at the same accuracy. Apparel carries most of it (7 to 17 right values). In Phase 6 the two tied. It needs about 2 more searches per product.
4. **Accuracy is 83 to 89%, below the 95% goal, in every run.** Calibration and review tables below.
5. **The level on new products is low: 51% at best for the fixed pipeline.** Bookcases 41%, apparel and furniture 50%, headphones 68%.

## Predictions (rule 3)
| | Guess | Result |
|---|---|---|
| VR: best run under 55% coverage | | Fixed pipeline, all 40: 58%. On the 30 new products: 51%. The agent on its 25: 64% |
| Claude: best run 55 to 62%, accuracy 82 to 88% | think so | 58% and 87%: right |
| Claude: B over A 1 to 3 points, a tie | think so | Wrong overall (+12); right on the 30 new products (+1) |
| Claude: C over B 3 to 6 points | guessing | +4: right |
| Claude: agent within 3 points of C | think so | Wrong: +13 |

## Limits
- 40 products; the agent on 25. One product is 2 to 4 points of a category.
- The monitors are held out, not untouched (scored in Phases 3 to 4b); they come with a description and a model number.
- The key for the 30 was made by helpers, not by VR: 109 values agreed in two blind passes, 6 settled by an adjudicator, 35 not graded. On the first helper's key as delivered the fixed runs score 39%, 50%, 55%: the same order.
- Three monitor key cells look wrong against the makers' documents (one more right value in every run). Not changed; VR's call.
- The first attempt (tags `cleanA` to `cleanG`) was discarded after an independent review; the mechanics were changed before this run, and the monitors' first-attempt numbers had been seen by then.
- Copies are for testing only (D124); the terms are not checked (assumption #57).
- Credits: 120 of the 150 allowed.

## Done check (rule 19), against the plan's "Done when"
1. Each change has a switch, a test and a replay line: yes for batches 1 to 4; `third_party_copy` and `agent_sees_more` have a switch and tests, and this test in place of a replay.
2. No change stays on that loses a right value without VR's yes: holds for D126 to D128. New here: today's rules lose 4 right values and add 6 wrong ones on the clean set. **Not put to VR yet.**
3. The clean test has run once for both versions with the standard report per category: fixed pipeline yes; **the agent on 25 of 40 products only.**
4. Explain-backs: moved to later by VR.

# The fixed pipeline's three runs, all 40 products: scores
```

===== clean2A (answer_key_clean.csv) =====
                   accuracy       coverage    filled  rej  high  med  low review publish  unseen  near
monitors      92% (35/38)    41% (35/86)   35/70     12     7   26    2      8       2       0     0
headphones   100% (15/15)    68% (15/22)   21/35      1     2   15    4      4       3       0     0
bookcases     86% (6/7)    22% (6/27)    9/40      4     0    8    1      3       5       1     0
apparel       82% (18/22)    47% (18/38)   24/40     11    10    8    6      6       2       0     1
furniture     85% (11/13)    39% (11/28)   18/35      3     2    9    7      3       4       0     1
all           89% (85/95)    42% (85/201)  107/220    31    21   66   20     24      16       1     2

calibration (right / graded, per confidence level):
  monitors   high 5/6 (83%)   medium 28/30 (93%)   low 2/2 (100%)
  headphones high 2/2 (100%)   medium 11/11 (100%)   low 2/2 (100%)
  bookcases  high -   medium 5/6 (83%)   low 1/1 (100%)
  apparel    high 9/9 (100%)   medium 5/8 (62%)   low 4/5 (80%)
  furniture  high 2/2 (100%)   medium 6/8 (75%)   low 3/3 (100%)
  all        high 18/19 (95%)   medium 55/63 (87%)   low 12/13 (92%)

review by main reason (products, with a wrong value):
  a low value             11     1
  rejected fields         11     5
  medium 20% sample        2     0
  published               16     1

===== clean2B (answer_key_clean.csv) =====
                   accuracy       coverage    filled  rej  high  med  low review publish  unseen  near
monitors      94% (58/62)    67% (58/86)   53/70     12     6   43    4     10       0       0     0
headphones    88% (14/16)    64% (14/22)   22/35      1     2   17    3      4       3       2     0
bookcases     83% (5/6)    19% (5/27)    8/40      3     0    7    1      3       5       0     0
apparel       82% (18/22)    47% (18/38)   24/40      9    11    8    5      4       4       0     1
furniture     74% (14/19)    50% (14/28)   25/35      2     4    9   12      4       3       2     1
all           87% (109/125)    54% (109/201)  132/220    27    23   84   25     25      15       4     2

calibration (right / graded, per confidence level):
  monitors   high 4/5 (80%)   medium 49/51 (96%)   low 5/6 (83%)
  headphones high 2/2 (100%)   medium 11/13 (85%)   low 1/1 (100%)
  bookcases  high -   medium 5/5 (100%)   low 0/1 (0%)
  apparel    high 10/10 (100%)   medium 5/8 (62%)   low 3/4 (75%)
  furniture  high 2/4 (50%)   medium 6/8 (75%)   low 6/7 (86%)
  all        high 18/21 (86%)   medium 76/85 (89%)   low 15/19 (79%)

review by main reason (products, with a wrong value):
  a low value             12     4
  rejected fields         10     5
  medium 20% sample        3     0
  published               15     2

===== clean2C (answer_key_clean.csv) =====
                   accuracy       coverage    filled  rej  high  med  low review publish  unseen  near
monitors      94% (58/62)    67% (58/86)   53/70     12     6   43    4     10       0       0     0
headphones    83% (15/18)    68% (15/22)   24/35      1     2   17    5      5       2       2     0
bookcases     85% (11/13)    41% (11/27)   21/40      6     0    6   15      5       3       0     0
apparel       83% (19/23)    50% (19/38)   25/40      8    11    8    6      4       4       0     1
furniture     74% (14/19)    50% (14/28)   26/35      2     4   10   12      4       3       2     1
all           87% (117/135)    58% (117/201)  149/220    29    23   84   42     28      12       4     2

calibration (right / graded, per confidence level):
  monitors   high 4/5 (80%)   medium 49/51 (96%)   low 5/6 (83%)
  headphones high 2/2 (100%)   medium 11/13 (85%)   low 2/3 (67%)
  bookcases  high -   medium 4/4 (100%)   low 7/9 (78%)
  apparel    high 10/10 (100%)   medium 5/8 (62%)   low 4/5 (80%)
  furniture  high 2/4 (50%)   medium 6/8 (75%)   low 6/7 (86%)
  all        high 18/21 (86%)   medium 75/84 (89%)   low 24/30 (80%)

review by main reason (products, with a wrong value):
  a low value             17     6
  rejected fields          9     4
  medium 20% sample        2     0
  published               12     2
```

# The fixed pipeline's three runs: tables

### 1. Values per category (of the values the key knows)

| Category | Version | Key values | Filled | Right | Wrong | Rejected by our checks | Blank | Coverage | Accuracy |
|---|---|---|---|---|---|---|---|---|---|
| monitors | A, Phase 6 rules | 86 | 38 | 35 | 3 | 12 | 36 | 41% | 92% |
| monitors | B, today's rules | 86 | 62 | 58 | 4 | 12 | 12 | 67% | 94% |
| monitors | C, B plus copies | 86 | 62 | 58 | 4 | 12 | 12 | 67% | 94% |
| headphones | A, Phase 6 rules | 22 | 15 | 15 | 0 | 1 | 6 | 68% | 100% |
| headphones | B, today's rules | 22 | 16 | 14 | 2 | 1 | 5 | 64% | 88% |
| headphones | C, B plus copies | 22 | 18 | 15 | 3 | 1 | 3 | 68% | 83% |
| bookcases | A, Phase 6 rules | 27 | 7 | 6 | 1 | 4 | 16 | 22% | 86% |
| bookcases | B, today's rules | 27 | 6 | 5 | 1 | 3 | 18 | 19% | 83% |
| bookcases | C, B plus copies | 27 | 13 | 11 | 2 | 4 | 10 | 41% | 85% |
| apparel | A, Phase 6 rules | 38 | 22 | 18 | 4 | 11 | 5 | 47% | 82% |
| apparel | B, today's rules | 38 | 22 | 18 | 4 | 9 | 7 | 47% | 82% |
| apparel | C, B plus copies | 38 | 23 | 19 | 4 | 8 | 7 | 50% | 83% |
| furniture | A, Phase 6 rules | 28 | 13 | 11 | 2 | 3 | 12 | 39% | 85% |
| furniture | B, today's rules | 28 | 19 | 14 | 5 | 2 | 7 | 50% | 74% |
| furniture | C, B plus copies | 28 | 19 | 14 | 5 | 2 | 7 | 50% | 74% |
| all | A, Phase 6 rules | 201 | 95 | 85 | 10 | 31 | 75 | 42% | 89% |
| all | B, today's rules | 201 | 125 | 109 | 16 | 27 | 49 | 54% | 87% |
| all | C, B plus copies | 201 | 135 | 117 | 18 | 27 | 39 | 58% | 87% |

### 2. Where filled values came from

| Version | Read from | Filled | Right | Accuracy | Right / filled per category |
|---|---|---|---|---|---|
| A, Phase 6 rules | a web page | 85 | 76 | 89% | monitors 32/35, headphones 14/14, bookcases 2/2, apparel 17/21, furniture 11/13 |
| A, Phase 6 rules | the seller's title | 9 | 8 | 89% | monitors 2/2, headphones 1/1, bookcases 4/5, apparel 1/1, furniture 0/0 |
| A, Phase 6 rules | the seller's description or other | 1 | 1 | 100% | monitors 1/1, headphones 0/0, bookcases 0/0, apparel 0/0, furniture 0/0 |
| B, today's rules | a web page | 116 | 101 | 87% | monitors 55/59, headphones 13/15, bookcases 1/1, apparel 18/22, furniture 14/19 |
| B, today's rules | the seller's title | 8 | 7 | 88% | monitors 2/2, headphones 1/1, bookcases 4/5, apparel 0/0, furniture 0/0 |
| B, today's rules | the seller's description or other | 1 | 1 | 100% | monitors 1/1, headphones 0/0, bookcases 0/0, apparel 0/0, furniture 0/0 |
| C, B plus copies | a web page | 130 | 112 | 86% | monitors 55/59, headphones 15/18, bookcases 9/11, apparel 19/23, furniture 14/19 |
| C, B plus copies | the seller's title | 4 | 4 | 100% | monitors 2/2, headphones 0/0, bookcases 2/2, apparel 0/0, furniture 0/0 |
| C, B plus copies | the seller's description or other | 1 | 1 | 100% | monitors 1/1, headphones 0/0, bookcases 0/0, apparel 0/0, furniture 0/0 |

### 3. Confidence: how often each level is right (right / filled)

| Category | Version | High | Medium | Low |
|---|---|---|---|---|
| monitors | A, Phase 6 rules | 5/6 (83%) | 28/30 (93%) | 2/2 (100%) |
| monitors | B, today's rules | 4/5 (80%) | 49/51 (96%) | 5/6 (83%) |
| monitors | C, B plus copies | 4/5 (80%) | 49/51 (96%) | 5/6 (83%) |
| headphones | A, Phase 6 rules | 2/2 (100%) | 11/11 (100%) | 2/2 (100%) |
| headphones | B, today's rules | 2/2 (100%) | 11/13 (85%) | 1/1 (100%) |
| headphones | C, B plus copies | 2/2 (100%) | 11/13 (85%) | 2/3 (67%) |
| bookcases | A, Phase 6 rules | - | 5/6 (83%) | 1/1 (100%) |
| bookcases | B, today's rules | - | 5/5 (100%) | 0/1 (0%) |
| bookcases | C, B plus copies | - | 4/4 (100%) | 7/9 (78%) |
| apparel | A, Phase 6 rules | 9/9 (100%) | 5/8 (62%) | 4/5 (80%) |
| apparel | B, today's rules | 10/10 (100%) | 5/8 (62%) | 3/4 (75%) |
| apparel | C, B plus copies | 10/10 (100%) | 5/8 (62%) | 4/5 (80%) |
| furniture | A, Phase 6 rules | 2/2 (100%) | 6/8 (75%) | 3/3 (100%) |
| furniture | B, today's rules | 2/4 (50%) | 6/8 (75%) | 6/7 (86%) |
| furniture | C, B plus copies | 2/4 (50%) | 6/8 (75%) | 6/7 (86%) |
| all | A, Phase 6 rules | 18/19 (95%) | 55/63 (87%) | 12/13 (92%) |
| all | B, today's rules | 18/21 (86%) | 76/85 (89%) | 15/19 (79%) |
| all | C, B plus copies | 18/21 (86%) | 75/84 (89%) | 24/30 (80%) |

### 4a. Review per category

| Category | Version | Products | To review | of those, with a wrong value | Published | of those, with a wrong value | Wrong values out unseen |
|---|---|---|---|---|---|---|---|
| monitors | A, Phase 6 rules | 10 | 8 | 2 | 2 | 0 | 0 |
| monitors | B, today's rules | 10 | 10 | 3 | 0 | 0 | 0 |
| monitors | C, B plus copies | 10 | 10 | 3 | 0 | 0 | 0 |
| headphones | A, Phase 6 rules | 7 | 4 | 0 | 3 | 0 | 0 |
| headphones | B, today's rules | 7 | 4 | 0 | 3 | 1 | 2 |
| headphones | C, B plus copies | 7 | 5 | 1 | 2 | 1 | 2 |
| bookcases | A, Phase 6 rules | 8 | 3 | 0 | 5 | 1 | 1 |
| bookcases | B, today's rules | 8 | 3 | 1 | 5 | 0 | 0 |
| bookcases | C, B plus copies | 8 | 5 | 1 | 3 | 0 | 0 |
| apparel | A, Phase 6 rules | 8 | 6 | 3 | 2 | 0 | 0 |
| apparel | B, today's rules | 8 | 4 | 3 | 4 | 0 | 0 |
| apparel | C, B plus copies | 8 | 4 | 3 | 4 | 0 | 0 |
| furniture | A, Phase 6 rules | 7 | 3 | 1 | 4 | 0 | 0 |
| furniture | B, today's rules | 7 | 4 | 2 | 3 | 1 | 2 |
| furniture | C, B plus copies | 7 | 4 | 2 | 3 | 1 | 2 |
| all | A, Phase 6 rules | 40 | 24 | 6 | 16 | 1 | 1 |
| all | B, today's rules | 40 | 25 | 9 | 15 | 2 | 4 |
| all | C, B plus copies | 40 | 28 | 10 | 12 | 2 | 4 |

### 4b. Why products went to review (first rule that fires; * = has a wrong value)

| Version | Main reason | Products | With a wrong value | Which (samples only) |
|---|---|---|---|---|
| A, Phase 6 rules | a low value | 11 | 1 |  |
| A, Phase 6 rules | rejected fields | 11 | 5 |  |
| A, Phase 6 rules | medium 20% sample | 2 | 0 | CH3, CB4 |
| A, Phase 6 rules | published | 16 | 1 |  |
| B, today's rules | a low value | 12 | 4 |  |
| B, today's rules | rejected fields | 10 | 5 |  |
| B, today's rules | medium 20% sample | 3 | 0 | ic-31982624, CH3, CB4 |
| B, today's rules | published | 15 | 2 |  |
| C, B plus copies | a low value | 17 | 6 |  |
| C, B plus copies | rejected fields | 9 | 4 |  |
| C, B plus copies | medium 20% sample | 2 | 0 | ic-31982624, CH3 |
| C, B plus copies | published | 12 | 2 |  |

### 5a. Our own pages: from search result to usable page (a third party's copies are in 5d)

| Category | Version | Pages looked at | Skipped: site refuses us or is left alone | Download failed | Downloaded | Rejected: review, list or comparison page | Rejected: not our product (low score) | Rejected: fewer than 2 of our fields | Usable | Usable / downloaded | Products with a usable page of our own |
|---|---|---|---|---|---|---|---|---|---|---|---|
| monitors | A, Phase 6 rules | 51 | 3 | 11 | 37 | 1 | 24 | 0 | 12 | 32% | 7 of 10 |
| monitors | B, today's rules | 72 | 14 | 22 | 36 | 3 | 11 | 0 | 22 | 61% | 9 of 10 |
| monitors | C, B plus copies | 72 | 14 | 22 | 36 | 3 | 11 | 0 | 22 | 61% | 9 of 10 |
| headphones | A, Phase 6 rules | 31 | 3 | 8 | 20 | 2 | 12 | 0 | 6 | 30% | 6 of 7 |
| headphones | B, today's rules | 60 | 19 | 18 | 23 | 7 | 10 | 0 | 6 | 26% | 6 of 7 |
| headphones | C, B plus copies | 60 | 19 | 18 | 23 | 7 | 10 | 0 | 6 | 26% | 6 of 7 |
| bookcases | A, Phase 6 rules | 72 | 5 | 18 | 49 | 9 | 35 | 2 | 3 | 6% | 2 of 8 |
| bookcases | B, today's rules | 112 | 31 | 28 | 53 | 12 | 38 | 2 | 1 | 2% | 1 of 8 |
| bookcases | C, B plus copies | 112 | 31 | 28 | 53 | 12 | 38 | 2 | 1 | 2% | 1 of 8 |
| apparel | A, Phase 6 rules | 28 | 10 | 2 | 16 | 0 | 2 | 0 | 14 | 88% | 8 of 8 |
| apparel | B, today's rules | 32 | 10 | 4 | 18 | 0 | 1 | 0 | 17 | 94% | 8 of 8 |
| apparel | C, B plus copies | 32 | 10 | 4 | 18 | 0 | 1 | 0 | 17 | 94% | 8 of 8 |
| furniture | A, Phase 6 rules | 58 | 21 | 6 | 31 | 3 | 18 | 2 | 8 | 26% | 5 of 7 |
| furniture | B, today's rules | 69 | 28 | 16 | 25 | 5 | 10 | 0 | 10 | 40% | 6 of 7 |
| furniture | C, B plus copies | 69 | 28 | 16 | 25 | 5 | 10 | 0 | 10 | 40% | 6 of 7 |
| all | A, Phase 6 rules | 240 | 42 | 45 | 153 | 15 | 91 | 4 | 43 | 28% | 28 of 40 |
| all | B, today's rules | 345 | 102 | 88 | 155 | 27 | 70 | 2 | 56 | 36% | 30 of 40 |
| all | C, B plus copies | 345 | 102 | 88 | 155 | 27 | 70 | 2 | 56 | 36% | 30 of 40 |

### 5b. Why downloads failed

| Version | Reason | Pages |
|---|---|---|
| A, Phase 6 rules | refused, a wall or a bot check | 17 |
| A, Phase 6 rules | the site's server failed (500, 502, 503) | 14 |
| A, Phase 6 rules | page gone (404, 410) | 5 |
| A, Phase 6 rules | other (address not found, offline) | 4 |
| A, Phase 6 rules | timed out | 3 |
| A, Phase 6 rules | certificate error | 1 |
| A, Phase 6 rules | connection dropped | 1 |
| B, today's rules | refused, a wall or a bot check | 39 |
| B, today's rules | the site's server failed (500, 502, 503) | 17 |
| B, today's rules | an empty page (a shell that needs a browser) | 11 |
| B, today's rules | page gone (404, 410) | 9 |
| B, today's rules | timed out | 5 |
| B, today's rules | other (address not found, offline) | 4 |
| B, today's rules | certificate error | 2 |
| B, today's rules | connection dropped | 1 |
| C, B plus copies | refused, a wall or a bot check | 39 |
| C, B plus copies | the site's server failed (500, 502, 503) | 17 |
| C, B plus copies | an empty page (a shell that needs a browser) | 11 |
| C, B plus copies | page gone (404, 410) | 9 |
| C, B plus copies | timed out | 5 |
| C, B plus copies | other (address not found, offline) | 4 |
| C, B plus copies | certificate error | 2 |
| C, B plus copies | connection dropped | 1 |

### 5d. A third party's copies (test only): read of judged, by why we had no page of our own

| Category | Version | Copies read of copies judged | The site refuses us | A wall or an empty page, site left alone for the product | The download failed (time-out, error, page gone) | Products whose only usable pages are copies |
|---|---|---|---|---|---|---|
| monitors | C, B plus copies | 10 of 23 | 6 of 9 | 3 of 10 | 1 of 4 | 0 |
| headphones | C, B plus copies | 6 of 16 | 1 of 5 | 4 of 6 | 1 of 5 | 1 |
| bookcases | C, B plus copies | 8 of 17 | 2 of 8 | 2 of 2 | 4 of 7 | 4 |
| apparel | C, B plus copies | 4 of 13 | 3 of 12 | 1 of 1 | 0 of 0 | 0 |
| furniture | C, B plus copies | 3 of 21 | 0 of 11 | 3 of 9 | 0 of 1 | 0 |
| all | C, B plus copies | 31 of 90 | 12 of 45 | 13 of 28 | 6 of 17 | 5 |

### 5c. The best page per product

| Category | Version | Brand site | Spec page or PDF | Other site | No usable page | Strong match (score 0.8 or more) |
|---|---|---|---|---|---|---|
| monitors | A, Phase 6 rules | 3 | 0 | 4 | 3 | 4 |
| monitors | B, today's rules | 3 | 0 | 6 | 1 | 7 |
| monitors | C, B plus copies | 3 | 0 | 6 | 1 | 7 |
| headphones | A, Phase 6 rules | 4 | 0 | 2 | 1 | 4 |
| headphones | B, today's rules | 4 | 0 | 2 | 1 | 3 |
| headphones | C, B plus copies | 4 | 0 | 3 | 0 | 4 |
| bookcases | A, Phase 6 rules | 0 | 0 | 2 | 6 | 2 |
| bookcases | B, today's rules | 0 | 0 | 1 | 7 | 1 |
| bookcases | C, B plus copies | 0 | 0 | 5 | 3 | 3 |
| apparel | A, Phase 6 rules | 7 | 0 | 1 | 0 | 6 |
| apparel | B, today's rules | 7 | 0 | 1 | 0 | 6 |
| apparel | C, B plus copies | 7 | 0 | 1 | 0 | 6 |
| furniture | A, Phase 6 rules | 3 | 0 | 2 | 2 | 3 |
| furniture | B, today's rules | 2 | 0 | 4 | 1 | 2 |
| furniture | C, B plus copies | 2 | 0 | 4 | 1 | 2 |
| all | A, Phase 6 rules | 17 | 0 | 11 | 12 | 19 |
| all | B, today's rules | 16 | 0 | 14 | 10 | 19 |
| all | C, B plus copies | 16 | 0 | 19 | 5 | 22 |

### 6. The values we did not get right, by cause

| Category | Version | Key values | Right | Not right | No usable page for the product | Blank: no page we read states it | Blank: a page states it, not read | Rejected by our checks: a page states the key's value | Rejected: no page states the key's value | Wrong value filled |
|---|---|---|---|---|---|---|---|---|---|---|
| monitors | A, Phase 6 rules | 86 | 35 | 51 | 24 | 9 | 5 | 7 | 3 | 3 |
| monitors | B, today's rules | 86 | 58 | 28 | 1 | 2 | 9 | 10 | 2 | 4 |
| monitors | C, B plus copies | 86 | 58 | 28 | 1 | 2 | 9 | 10 | 2 | 4 |
| headphones | A, Phase 6 rules | 22 | 15 | 7 | 3 | 3 | 0 | 0 | 1 | 0 |
| headphones | B, today's rules | 22 | 14 | 8 | 3 | 1 | 1 | 0 | 1 | 2 |
| headphones | C, B plus copies | 22 | 15 | 7 | 0 | 2 | 1 | 0 | 1 | 3 |
| bookcases | A, Phase 6 rules | 27 | 6 | 21 | 14 | 2 | 0 | 3 | 1 | 1 |
| bookcases | B, today's rules | 27 | 5 | 22 | 18 | 0 | 0 | 3 | 0 | 1 |
| bookcases | C, B plus copies | 27 | 11 | 16 | 10 | 0 | 0 | 3 | 1 | 2 |
| apparel | A, Phase 6 rules | 38 | 18 | 20 | 0 | 4 | 1 | 3 | 8 | 4 |
| apparel | B, today's rules | 38 | 18 | 20 | 0 | 6 | 1 | 3 | 6 | 4 |
| apparel | C, B plus copies | 38 | 19 | 19 | 0 | 6 | 1 | 3 | 5 | 4 |
| furniture | A, Phase 6 rules | 28 | 11 | 17 | 9 | 0 | 3 | 1 | 2 | 2 |
| furniture | B, today's rules | 28 | 14 | 14 | 5 | 0 | 2 | 0 | 2 | 5 |
| furniture | C, B plus copies | 28 | 14 | 14 | 5 | 0 | 2 | 0 | 2 | 5 |
| all | A, Phase 6 rules | 201 | 85 | 116 | 50 | 18 | 9 | 14 | 15 | 10 |
| all | B, today's rules | 201 | 109 | 92 | 27 | 9 | 13 | 16 | 11 | 16 |
| all | C, B plus copies | 201 | 117 | 84 | 16 | 10 | 13 | 16 | 11 | 18 |

### 6b. Which values (rough search; check before acting on one)

- **A, Phase 6 rules, blank not on page** (18): ports 5, material_percent 2, color 1, refresh_rate 1, panel_type 1, dimensions 1, noise_cancelling 1, battery_life 1, wearing_style 1, width 1, depth 1, material 1, care 1
  - ic-120589481 color; ic-120589481 ports:Audio; ic-121567893 refresh_rate; ic-121567893 panel_type; ic-121567893 ports:HDMI; ic-121567893 ports:DP; ic-121567893 ports:VGA; ic-121567893 ports:Audio; ic-121567893 dimensions; CH6 noise_cancelling; CH6 battery_life; CH7 wearing_style; CB6 width; CB6 depth; CA2 material; CA2 material_percent; CA3 material_percent; CA7 care
- **A, Phase 6 rules, blank on page** (9): ports 3, dimensions 2, closure 1, width 1, height 1, weight 1
  - ic-120589481 ports:USB-C; ic-120589481 dimensions; ic-18639109 ports:VGA; ic-88696494 ports:Audio; ic-88696494 dimensions; CA2 closure; CF4 width; CF4 height; CF4 weight
- **A, Phase 6 rules, rejected not on page** (15): care 3, color 2, material 2, closure 2, fit 2, ports 1, wearing_style 1, height 1, depth 1
  - ic-31982624 color; ic-37882587 color; ic-37882587 ports:Audio; CH4 wearing_style; CB6 material; CA1 closure; CA2 fit; CA2 care; CA3 material; CA3 fit; CA3 care; CA4 closure; CA5 care; CF2 height; CF2 depth
- **A, Phase 6 rules, rejected on page** (14): ports 3, dimensions 3, depth 2, material_percent 2, color 1, width 1, height 1, closure 1
  - ic-120589481 ports:HDMI; ic-120589481 ports:DP; ic-18639109 color; ic-31982624 dimensions; ic-37882587 ports:VGA; ic-37882587 dimensions; ic-89384008 dimensions; CB3 width; CB3 height; CB3 depth; CA1 material_percent; CA4 material_percent; CA7 closure; CF4 depth
- **B, today's rules, blank not on page** (9): material 2, material_percent 2, color 1, ports 1, wearing_style 1, fit 1, care 1
  - ic-120589481 color; ic-120589481 ports:Audio; CH7 wearing_style; CA2 material; CA2 material_percent; CA3 material; CA3 material_percent; CA3 fit; CA7 care
- **B, today's rules, blank on page** (13): ports 6, dimensions 3, connection 1, closure 1, height 1, weight 1
  - ic-120589481 ports:USB-C; ic-120589481 dimensions; ic-121567893 ports:DP; ic-121567893 ports:Audio; ic-121567893 dimensions; ic-131625192 ports:USB-C; ic-18639109 ports:VGA; ic-88696494 ports:Audio; ic-88696494 dimensions; CH7 connection; CA2 closure; CF4 height; CF4 weight
- **B, today's rules, rejected not on page** (11): care 3, closure 2, color 1, ports 1, wearing_style 1, fit 1, height 1, depth 1
  - ic-37882587 color; ic-37882587 ports:Audio; CH4 wearing_style; CA1 closure; CA2 fit; CA2 care; CA3 care; CA4 closure; CA5 care; CF2 height; CF2 depth
- **B, today's rules, rejected on page** (16): ports 6, dimensions 3, material_percent 2, color 1, width 1, height 1, depth 1, closure 1
  - ic-120589481 ports:HDMI; ic-120589481 ports:DP; ic-131625192 ports:HDMI; ic-131625192 ports:DP; ic-131625192 dimensions; ic-18639109 color; ic-37882587 ports:USB-A; ic-37882587 ports:VGA; ic-37882587 dimensions; ic-89384008 dimensions; CB3 width; CB3 height; CB3 depth; CA1 material_percent; CA3 closure; CA4 material_percent
- **C, B plus copies, blank not on page** (10): material 2, material_percent 2, color 1, ports 1, noise_cancelling 1, wearing_style 1, fit 1, care 1
  - ic-120589481 color; ic-120589481 ports:Audio; CH5 noise_cancelling; CH7 wearing_style; CA2 material; CA2 material_percent; CA3 material; CA3 material_percent; CA3 fit; CA7 care
- **C, B plus copies, blank on page** (13): ports 6, dimensions 3, connection 1, closure 1, height 1, weight 1
  - ic-120589481 ports:USB-C; ic-120589481 dimensions; ic-121567893 ports:DP; ic-121567893 ports:Audio; ic-121567893 dimensions; ic-131625192 ports:USB-C; ic-18639109 ports:VGA; ic-88696494 ports:Audio; ic-88696494 dimensions; CH7 connection; CA2 closure; CF4 height; CF4 weight
- **C, B plus copies, rejected not on page** (11): closure 2, care 2, color 1, ports 1, wearing_style 1, shelves 1, fit 1, height 1, depth 1
  - ic-37882587 color; ic-37882587 ports:Audio; CH4 wearing_style; CB7 shelves; CA1 closure; CA2 fit; CA2 care; CA3 care; CA4 closure; CF2 height; CF2 depth
- **C, B plus copies, rejected on page** (16): ports 6, dimensions 3, material_percent 2, color 1, width 1, height 1, depth 1, closure 1
  - ic-120589481 ports:HDMI; ic-120589481 ports:DP; ic-131625192 ports:HDMI; ic-131625192 ports:DP; ic-131625192 dimensions; ic-18639109 color; ic-37882587 ports:USB-A; ic-37882587 ports:VGA; ic-37882587 dimensions; ic-89384008 dimensions; CB3 width; CB3 height; CB3 depth; CA1 material_percent; CA3 closure; CA4 material_percent

### 8. Each run against the one before it (values)

| From -> to | Category | Right values gained | Right values lost | Net | New wrong values | Wrong values gone |
|---|---|---|---|---|---|---|
| A, Phase 6 rules -> B, today's rules | monitors | 24 | 1 | 23 | 1 | 0 |
| A, Phase 6 rules -> B, today's rules | headphones | 0 | 1 | -1 | 2 | 0 |
| A, Phase 6 rules -> B, today's rules | bookcases | 0 | 1 | -1 | 0 | 0 |
| A, Phase 6 rules -> B, today's rules | apparel | 1 | 1 | 0 | 0 | 0 |
| A, Phase 6 rules -> B, today's rules | furniture | 3 | 0 | 3 | 3 | 0 |
| A, Phase 6 rules -> B, today's rules | all | 28 | 4 | 24 | 6 | 0 |
| B, today's rules -> C, B plus copies | monitors | 0 | 0 | 0 | 0 | 0 |
| B, today's rules -> C, B plus copies | headphones | 1 | 0 | 1 | 1 | 0 |
| B, today's rules -> C, B plus copies | bookcases | 6 | 0 | 6 | 1 | 0 |
| B, today's rules -> C, B plus copies | apparel | 1 | 0 | 1 | 0 | 0 |
| B, today's rules -> C, B plus copies | furniture | 0 | 0 | 0 | 0 | 0 |
| B, today's rules -> C, B plus copies | all | 8 | 0 | 8 | 2 | 0 |

### 9. Cost per product (seconds are left out: the runs share saved pages and model answers, so their times say which run went first, not what a version costs)

| Version | Products | Searches needed (1 credit each, with nothing saved) | Pages that cost a page | Copies read |
|---|---|---|---|---|
| A, Phase 6 rules | 40 | 1.4 | 5.0 | 0.0 |
| B, today's rules | 40 | 1.4 | 4.0 | 0.0 |
| C, B plus copies | 40 | 1.4 | 4.0 | 0.8 |

# The agent against run C, on the agent's 25 products: scores
```
only the 25 products of run clean2G

===== clean2C (answer_key_clean.csv) =====
                   accuracy       coverage    filled  rej  high  med  low review publish  unseen  near
monitors      92% (33/36)    65% (33/51)   29/35      6     3   23    3      5       0       0     0
headphones    92% (12/13)    80% (12/15)   18/25      1     2   13    3      4       1       0     0
bookcases     67% (4/6)    27% (4/15)   11/25      5     0    4    7      3       2       0     0
apparel       70% (7/10)    29% (7/24)   11/25      8     3    7    1      2       3       0     0
furniture     67% (8/12)    38% (8/21)   16/25      2     4    9    3      2       3       2     1
all           83% (64/77)    51% (64/126)   85/135    22    12   56   17     16       9       2     1

calibration (right / graded, per confidence level):
  monitors   high 3/3 (100%)   medium 26/28 (93%)   low 4/5 (80%)
  headphones high 2/2 (100%)   medium 9/9 (100%)   low 1/2 (50%)
  bookcases  high -   medium 2/2 (100%)   low 2/4 (50%)
  apparel    high 2/2 (100%)   medium 4/7 (57%)   low 1/1 (100%)
  furniture  high 2/4 (50%)   medium 5/7 (71%)   low 1/1 (100%)
  all        high 9/11 (82%)   medium 46/53 (87%)   low 9/13 (69%)

review by main reason (products, with a wrong value):
  a low value              9     4
  rejected fields          6     3
  medium 20% sample        1     0
  published                9     1

===== clean2G (answer_key_clean.csv) =====
                   accuracy       coverage    filled  rej  high  med  low review publish  unseen  near
monitors      95% (37/39)    73% (37/51)   31/35      6     5   24    2      5       0       0     0
headphones    86% (12/14)    80% (12/15)   18/25      1     5    7    6      4       1       0     0
bookcases     67% (6/9)    40% (6/15)   14/25      6     0    6    8      4       1       0     0
apparel       85% (17/20)    71% (17/24)   21/25      1     0   13    8      4       1       0     0
furniture     56% (9/16)    43% (9/21)   20/25      0     1    7   12      3       2       3     2
all           83% (81/98)    64% (81/126)  104/135    14    11   57   36     20       5       3     2

calibration (right / graded, per confidence level):
  monitors   high 5/5 (100%)   medium 31/32 (97%)   low 1/2 (50%)
  headphones high 4/4 (100%)   medium 7/7 (100%)   low 1/3 (33%)
  bookcases  high -   medium 3/4 (75%)   low 3/5 (60%)
  apparel    high -   medium 10/12 (83%)   low 7/8 (88%)
  furniture  high 1/1 (100%)   medium 3/6 (50%)   low 5/9 (56%)
  all        high 10/10 (100%)   medium 54/61 (89%)   low 17/27 (63%)

review by main reason (products, with a wrong value):
  a low value             15     7
  rejected fields          5     1
  published                5     1
```

# The agent against run C: tables

### 1. Values per category (of the values the key knows)

| Category | Version | Key values | Filled | Right | Wrong | Rejected by our checks | Blank | Coverage | Accuracy |
|---|---|---|---|---|---|---|---|---|---|
| monitors | C, on the agent's 25 | 51 | 36 | 33 | 3 | 6 | 9 | 65% | 92% |
| monitors | Agent G | 51 | 39 | 37 | 2 | 7 | 5 | 73% | 95% |
| headphones | C, on the agent's 25 | 15 | 13 | 12 | 1 | 1 | 1 | 80% | 92% |
| headphones | Agent G | 15 | 14 | 12 | 2 | 1 | 0 | 80% | 86% |
| bookcases | C, on the agent's 25 | 15 | 6 | 4 | 2 | 3 | 6 | 27% | 67% |
| bookcases | Agent G | 15 | 9 | 6 | 3 | 3 | 3 | 40% | 67% |
| apparel | C, on the agent's 25 | 24 | 10 | 7 | 3 | 8 | 6 | 29% | 70% |
| apparel | Agent G | 24 | 20 | 17 | 3 | 1 | 3 | 71% | 85% |
| furniture | C, on the agent's 25 | 21 | 12 | 8 | 4 | 2 | 7 | 38% | 67% |
| furniture | Agent G | 21 | 16 | 9 | 7 | 0 | 5 | 43% | 56% |
| all | C, on the agent's 25 | 126 | 77 | 64 | 13 | 20 | 29 | 51% | 83% |
| all | Agent G | 126 | 98 | 81 | 17 | 12 | 16 | 64% | 83% |

### 2. Where filled values came from

| Version | Read from | Filled | Right | Accuracy | Right / filled per category |
|---|---|---|---|---|---|
| C, on the agent's 25 | a web page | 75 | 62 | 83% | monitors 32/35, headphones 12/13, bookcases 3/5, apparel 7/10, furniture 8/12 |
| C, on the agent's 25 | the seller's title | 1 | 1 | 100% | monitors 0/0, headphones 0/0, bookcases 1/1, apparel 0/0, furniture 0/0 |
| C, on the agent's 25 | the seller's description or other | 1 | 1 | 100% | monitors 1/1, headphones 0/0, bookcases 0/0, apparel 0/0, furniture 0/0 |
| Agent G | a web page | 97 | 80 | 82% | monitors 37/39, headphones 12/14, bookcases 5/8, apparel 17/20, furniture 9/16 |
| Agent G | the seller's title | 1 | 1 | 100% | monitors 0/0, headphones 0/0, bookcases 1/1, apparel 0/0, furniture 0/0 |

### 3. Confidence: how often each level is right (right / filled)

| Category | Version | High | Medium | Low |
|---|---|---|---|---|
| monitors | C, on the agent's 25 | 3/3 (100%) | 26/28 (93%) | 4/5 (80%) |
| monitors | Agent G | 5/5 (100%) | 31/32 (97%) | 1/2 (50%) |
| headphones | C, on the agent's 25 | 2/2 (100%) | 9/9 (100%) | 1/2 (50%) |
| headphones | Agent G | 4/4 (100%) | 7/7 (100%) | 1/3 (33%) |
| bookcases | C, on the agent's 25 | - | 2/2 (100%) | 2/4 (50%) |
| bookcases | Agent G | - | 3/4 (75%) | 3/5 (60%) |
| apparel | C, on the agent's 25 | 2/2 (100%) | 4/7 (57%) | 1/1 (100%) |
| apparel | Agent G | - | 10/12 (83%) | 7/8 (88%) |
| furniture | C, on the agent's 25 | 2/4 (50%) | 5/7 (71%) | 1/1 (100%) |
| furniture | Agent G | 1/1 (100%) | 3/6 (50%) | 5/9 (56%) |
| all | C, on the agent's 25 | 9/11 (82%) | 46/53 (87%) | 9/13 (69%) |
| all | Agent G | 10/10 (100%) | 54/61 (89%) | 17/27 (63%) |

### 4a. Review per category

| Category | Version | Products | To review | of those, with a wrong value | Published | of those, with a wrong value | Wrong values out unseen |
|---|---|---|---|---|---|---|---|
| monitors | C, on the agent's 25 | 10 | 10 | 2 | 0 | 0 | 0 |
| monitors | Agent G | 5 | 5 | 1 | 0 | 0 | 0 |
| headphones | C, on the agent's 25 | 7 | 5 | 1 | 2 | 0 | 0 |
| headphones | Agent G | 5 | 4 | 2 | 1 | 0 | 0 |
| bookcases | C, on the agent's 25 | 8 | 5 | 1 | 3 | 0 | 0 |
| bookcases | Agent G | 5 | 4 | 2 | 1 | 0 | 0 |
| apparel | C, on the agent's 25 | 8 | 4 | 2 | 4 | 0 | 0 |
| apparel | Agent G | 5 | 4 | 2 | 1 | 0 | 0 |
| furniture | C, on the agent's 25 | 7 | 4 | 1 | 3 | 1 | 2 |
| furniture | Agent G | 5 | 3 | 1 | 2 | 1 | 3 |
| all | C, on the agent's 25 | 40 | 28 | 7 | 12 | 1 | 2 |
| all | Agent G | 25 | 20 | 8 | 5 | 1 | 3 |

### 4b. Why products went to review (first rule that fires; * = has a wrong value)

| Version | Main reason | Products | With a wrong value | Which (samples only) |
|---|---|---|---|---|
| C, on the agent's 25 | a low value | 17 | 4 |  |
| C, on the agent's 25 | rejected fields | 9 | 3 |  |
| C, on the agent's 25 | medium 20% sample | 2 | 0 | ic-31982624, CH3 |
| C, on the agent's 25 | published | 12 | 1 |  |
| Agent G | a low value | 15 | 7 |  |
| Agent G | rejected fields | 5 | 1 |  |
| Agent G | published | 5 | 1 |  |

### 5a. Our own pages: from search result to usable page (a third party's copies are in 5d)

| Category | Version | Pages looked at | Skipped: site refuses us or is left alone | Download failed | Downloaded | Rejected: review, list or comparison page | Rejected: not our product (low score) | Rejected: fewer than 2 of our fields | Usable | Usable / downloaded | Products with a usable page of our own |
|---|---|---|---|---|---|---|---|---|---|---|---|
| monitors | C, on the agent's 25 | 72 | 14 | 22 | 36 | 3 | 11 | 0 | 22 | 61% | 9 of 10 |
| monitors | Agent G | 41 | 6 | 13 | 22 | 0 | 8 | 0 | 14 | 64% | 5 of 5 |
| headphones | C, on the agent's 25 | 60 | 19 | 18 | 23 | 7 | 10 | 0 | 6 | 26% | 6 of 7 |
| headphones | Agent G | 34 | 5 | 10 | 19 | 3 | 6 | 0 | 10 | 53% | 3 of 5 |
| bookcases | C, on the agent's 25 | 112 | 31 | 28 | 53 | 12 | 38 | 2 | 1 | 2% | 1 of 8 |
| bookcases | Agent G | 34 | 9 | 10 | 15 | 3 | 9 | 0 | 3 | 20% | 2 of 5 |
| apparel | C, on the agent's 25 | 32 | 10 | 4 | 18 | 0 | 1 | 0 | 17 | 94% | 8 of 8 |
| apparel | Agent G | 27 | 4 | 7 | 16 | 0 | 0 | 1 | 15 | 94% | 4 of 5 |
| furniture | C, on the agent's 25 | 69 | 28 | 16 | 25 | 5 | 10 | 0 | 10 | 40% | 6 of 7 |
| furniture | Agent G | 32 | 8 | 11 | 13 | 0 | 4 | 0 | 9 | 69% | 4 of 5 |
| all | C, on the agent's 25 | 345 | 102 | 88 | 155 | 27 | 70 | 2 | 56 | 36% | 30 of 40 |
| all | Agent G | 168 | 32 | 51 | 85 | 6 | 27 | 1 | 51 | 60% | 18 of 25 |

### 5b. Why downloads failed

| Version | Reason | Pages |
|---|---|---|
| C, on the agent's 25 | refused, a wall or a bot check | 39 |
| C, on the agent's 25 | the site's server failed (500, 502, 503) | 17 |
| C, on the agent's 25 | an empty page (a shell that needs a browser) | 11 |
| C, on the agent's 25 | page gone (404, 410) | 9 |
| C, on the agent's 25 | timed out | 5 |
| C, on the agent's 25 | other (address not found, offline) | 4 |
| C, on the agent's 25 | certificate error | 2 |
| C, on the agent's 25 | connection dropped | 1 |
| Agent G | refused, a wall or a bot check | 33 |
| Agent G | an empty page (a shell that needs a browser) | 6 |
| Agent G | page gone (404, 410) | 5 |
| Agent G | other (address not found, offline) | 2 |
| Agent G | timed out | 2 |
| Agent G | the site's server failed (500, 502, 503) | 2 |
| Agent G | certificate error | 1 |

### 5d. A third party's copies (test only): read of judged, by why we had no page of our own

| Category | Version | Copies read of copies judged | The site refuses us | A wall or an empty page, site left alone for the product | The download failed (time-out, error, page gone) | Products whose only usable pages are copies |
|---|---|---|---|---|---|---|
| monitors | C, on the agent's 25 | 10 of 23 | 6 of 9 | 3 of 10 | 1 of 4 | 0 |
| headphones | C, on the agent's 25 | 6 of 16 | 1 of 5 | 4 of 6 | 1 of 5 | 1 |
| bookcases | C, on the agent's 25 | 8 of 17 | 2 of 8 | 2 of 2 | 4 of 7 | 4 |
| apparel | C, on the agent's 25 | 4 of 13 | 3 of 12 | 1 of 1 | 0 of 0 | 0 |
| furniture | C, on the agent's 25 | 3 of 21 | 0 of 11 | 3 of 9 | 0 of 1 | 0 |
| all | C, on the agent's 25 | 31 of 90 | 12 of 45 | 13 of 28 | 6 of 17 | 5 |
| monitors | Agent G | 10 of 18 | 8 of 10 | 0 of 4 | 2 of 4 | 0 |
| headphones | Agent G | 5 of 14 | 2 of 5 | 3 of 7 | 0 of 2 | 2 |
| bookcases | Agent G | 4 of 15 | 2 of 7 | 1 of 4 | 1 of 4 | 2 |
| apparel | Agent G | 7 of 11 | 4 of 7 | 2 of 3 | 1 of 1 | 1 |
| furniture | Agent G | 6 of 16 | 3 of 13 | 3 of 3 | 0 of 0 | 0 |
| all | Agent G | 32 of 74 | 19 of 42 | 9 of 21 | 4 of 11 | 5 |

### 5c. The best page per product

| Category | Version | Brand site | Spec page or PDF | Other site | No usable page | Strong match (score 0.8 or more) |
|---|---|---|---|---|---|---|
| monitors | C, on the agent's 25 | 3 | 0 | 6 | 1 | 7 |
| monitors | Agent G | 2 | 2 | 1 | 0 | 3 |
| headphones | C, on the agent's 25 | 4 | 0 | 3 | 0 | 4 |
| headphones | Agent G | 3 | 0 | 2 | 0 | 5 |
| bookcases | C, on the agent's 25 | 0 | 0 | 5 | 3 | 3 |
| bookcases | Agent G | 0 | 0 | 4 | 1 | 2 |
| apparel | C, on the agent's 25 | 7 | 0 | 1 | 0 | 6 |
| apparel | Agent G | 5 | 0 | 0 | 0 | 5 |
| furniture | C, on the agent's 25 | 2 | 0 | 4 | 1 | 2 |
| furniture | Agent G | 2 | 0 | 2 | 1 | 3 |
| all | C, on the agent's 25 | 16 | 0 | 19 | 5 | 22 |
| all | Agent G | 12 | 2 | 9 | 2 | 18 |

### 6. The values we did not get right, by cause

| Category | Version | Key values | Right | Not right | No usable page for the product | Blank: no page we read states it | Blank: a page states it, not read | Rejected by our checks: a page states the key's value | Rejected: no page states the key's value | Wrong value filled |
|---|---|---|---|---|---|---|---|---|---|---|
| monitors | C, on the agent's 25 | 51 | 33 | 18 | 0 | 2 | 7 | 6 | 0 | 3 |
| monitors | Agent G | 51 | 37 | 14 | 0 | 0 | 5 | 7 | 0 | 2 |
| headphones | C, on the agent's 25 | 15 | 12 | 3 | 0 | 1 | 0 | 0 | 1 | 1 |
| headphones | Agent G | 15 | 12 | 3 | 0 | 0 | 0 | 0 | 1 | 2 |
| bookcases | C, on the agent's 25 | 15 | 4 | 11 | 6 | 0 | 0 | 3 | 0 | 2 |
| bookcases | Agent G | 15 | 6 | 9 | 3 | 0 | 0 | 3 | 0 | 3 |
| apparel | C, on the agent's 25 | 24 | 7 | 17 | 0 | 5 | 1 | 3 | 5 | 3 |
| apparel | Agent G | 24 | 17 | 7 | 0 | 2 | 1 | 0 | 1 | 3 |
| furniture | C, on the agent's 25 | 21 | 8 | 13 | 5 | 0 | 2 | 0 | 2 | 4 |
| furniture | Agent G | 21 | 9 | 12 | 5 | 0 | 0 | 0 | 0 | 7 |
| all | C, on the agent's 25 | 126 | 64 | 62 | 11 | 8 | 10 | 12 | 8 | 13 |
| all | Agent G | 126 | 81 | 45 | 8 | 2 | 6 | 10 | 2 | 17 |

### 6b. Which values (rough search; check before acting on one)

- **Agent G, blank not on page** (2): material 1, material_percent 1
  - CA2 material; CA2 material_percent
- **Agent G, blank on page** (6): ports 4, dimensions 1, closure 1
  - ic-121567893 ports:DP; ic-121567893 ports:Audio; ic-121567893 dimensions; ic-131625192 ports:USB-C up; ic-18639109 ports:VGA; CA2 closure
- **Agent G, rejected not on page** (2): noise_cancelling 1, care 1
  - CH5 noise_cancelling; CA2 care
- **Agent G, rejected on page** (10): ports 5, dimensions 2, width 1, height 1, depth 1
  - ic-121567893 ports:VGA; ic-131625192 ports:HDMI; ic-131625192 ports:DP; ic-131625192 ports:USB-C; ic-131625192 ports:USB-A; ic-131625192 dimensions; ic-140241622 dimensions; CB3 width; CB3 height; CB3 depth
- **C, on the agent's 25, blank not on page** (8): material 2, material_percent 2, color 1, ports 1, noise_cancelling 1, fit 1
  - ic-120589481 color; ic-120589481 ports:Audio; CH5 noise_cancelling; CA2 material; CA2 material_percent; CA3 material; CA3 material_percent; CA3 fit
- **C, on the agent's 25, blank on page** (10): ports 5, dimensions 2, closure 1, height 1, weight 1
  - ic-120589481 ports:USB-C; ic-120589481 dimensions; ic-121567893 ports:DP; ic-121567893 ports:Audio; ic-121567893 dimensions; ic-131625192 ports:USB-C; ic-18639109 ports:VGA; CA2 closure; CF4 height; CF4 weight
- **C, on the agent's 25, rejected not on page** (8): closure 2, care 2, wearing_style 1, fit 1, height 1, depth 1
  - CH4 wearing_style; CA1 closure; CA2 fit; CA2 care; CA3 care; CA4 closure; CF2 height; CF2 depth
- **C, on the agent's 25, rejected on page** (12): ports 4, material_percent 2, dimensions 1, color 1, width 1, height 1, depth 1, closure 1
  - ic-120589481 ports:HDMI; ic-120589481 ports:DP; ic-131625192 ports:HDMI; ic-131625192 ports:DP; ic-131625192 dimensions; ic-18639109 color; CB3 width; CB3 height; CB3 depth; CA1 material_percent; CA3 closure; CA4 material_percent

### 7. The agent's steps

| Category | Products | Pages that cost a page | Copies read | Searches of its own | Results hidden (site refuses us, no copy) | Stopped by itself | Stopped by the 5-page limit | Ran out of steps |
|---|---|---|---|---|---|---|---|---|
| monitors | 5 | 22 | 10 | 10 | 0 | 0 | 2 | 3 |
| headphones | 5 | 19 | 5 | 8 | 0 | 1 | 2 | 2 |
| bookcases | 5 | 15 | 4 | 6 | 0 | 1 | 2 | 2 |
| apparel | 5 | 16 | 7 | 8 | 0 | 2 | 3 | 0 |
| furniture | 5 | 13 | 6 | 8 | 0 | 1 | 1 | 3 |
| all | 25 | 85 | 32 | 40 | 0 | 5 | 10 | 10 |
