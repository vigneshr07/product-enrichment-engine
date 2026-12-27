# The 20-page test: results (2026-12-27)

VR's idea: one search credit buys 20 results; read them all instead of a few. Plan, sign-off and guesses: `docs/phase6b-plan.md`, "The 20-page test". Fixed pipeline, the 40 clean-test products, 199 graded values (key corrected in 3 cells with VR's yes). **Not a clean score:** the stop problem was found on these products.

| Run | Coverage | Accuracy | Wrong values | Published without review | Wrong, out unseen |
|---|---|---|---|---|---|
| Today's rules (clean2B) | 55% (109) | 88% | 15 | 15 of 40 | 4 |
| Up to 5 pages, no early stop | 63% (125) | 87% | 19 | 13 | 2 |
| All 20 results | 70% (139) | 87% | 21 | 11 | 2 |
| All 20 + the provider's saved copies (test only) | 75% (150) | 87% | 23 | 6 | 2 |
| All 20 + the provider's extract call, saved copies as fallback (test only, 21 credits) | 75% (149) | 86% | 24 | 6 | 2 |

- **Reading all 20 results: +15 points, no search credits, same accuracy.** 30 right values gained, 6 more wrong.
- **Saved copies: +5 more points,** mostly bookcases (22% to 48%). Products with no usable page fall from 9 to 3.
- **The extract call adds nothing over the free saved copies** (103 of 151 refused pages came back; 3 values gained, 4 lost). Not worth its credits.
- **Agent against pipeline, the agent's 25 products (125 values):** pipeline with 20 pages 84 right, 14 wrong; agent 80 right, 17 wrong (the agent also had copies). About a tie: the agent's lead in the clean test came from reading more pages.
- **Ceiling, by a rough text search:** the pages of all 20 results state about 155 of 199 values (78%).
- **The price is review:** with copies 34 of 40 products go to a person, against 25 today.
- **What is left with copies (49):** wrong 23, lost in reading or checking 13, no usable page 9, on no page we read 4.
- **Guesses for all 20:** VR over 70%: 69.8%, just under. Claude 60 to 65%: too low.
- Cost: about 11 pages opened per product, against 4.
- By the signed plan: all 20 is clearly above 5 pages, so read all results. The ceiling is under 85%, so search results alone do not reach the goal.

# Scores
```

===== clean2B (answer_key_clean.csv) =====
                   accuracy       coverage    filled  rej  high  med  low review publish  unseen  near
monitors      95% (58/61)    69% (58/84)   53/70     12     6   43    4     10       0       0     0
headphones    88% (14/16)    64% (14/22)   22/35      1     2   17    3      4       3       2     0
bookcases     83% (5/6)    19% (5/27)    8/40      3     0    7    1      3       5       0     0
apparel       82% (18/22)    47% (18/38)   24/40      9    11    8    5      4       4       0     1
furniture     74% (14/19)    50% (14/28)   25/35      2     4    9   12      4       3       2     1
all           88% (109/124)    55% (109/199)  132/220    27    23   84   25     25      15       4     2

calibration (right / graded, per confidence level):
  monitors   high 5/5 (100%)   medium 49/51 (96%)   low 4/5 (80%)
  headphones high 2/2 (100%)   medium 11/13 (85%)   low 1/1 (100%)
  bookcases  high -   medium 5/5 (100%)   low 0/1 (0%)
  apparel    high 10/10 (100%)   medium 5/8 (62%)   low 3/4 (75%)
  furniture  high 2/4 (50%)   medium 6/8 (75%)   low 6/7 (86%)
  all        high 19/21 (90%)   medium 76/85 (89%)   low 14/18 (78%)

review by main reason (products, with a wrong value):
  a low value             12     4
  rejected fields         10     4
  medium 20% sample        3     0
  published               15     2

===== pages5 (answer_key_clean.csv) =====
                   accuracy       coverage    filled  rej  high  med  low review publish  unseen  near
monitors      93% (66/71)    79% (66/84)   59/70      8     7   44    8     10       0       0     0
headphones    88% (14/16)    64% (14/22)   22/35      1     4   13    5      4       3       2     0
bookcases     83% (5/6)    19% (5/27)    8/40      3     0    7    1      3       5       0     0
apparel       83% (25/30)    66% (25/38)   32/40      3    10   14    8      5       3       0     1
furniture     71% (15/21)    54% (15/28)   27/35      2     2   12   13      5       2       0     2
all           87% (125/144)    63% (125/199)  148/220    17    23   90   35     27      13       2     3

calibration (right / graded, per confidence level):
  monitors   high 6/6 (100%)   medium 53/55 (96%)   low 7/10 (70%)
  headphones high 4/4 (100%)   medium 8/10 (80%)   low 2/2 (100%)
  bookcases  high -   medium 5/5 (100%)   low 0/1 (0%)
  apparel    high 9/9 (100%)   medium 11/14 (79%)   low 5/7 (71%)
  furniture  high 2/2 (100%)   medium 7/11 (64%)   low 6/8 (75%)
  all        high 21/21 (100%)   medium 84/95 (88%)   low 20/28 (71%)

review by main reason (products, with a wrong value):
  a low value             16     7
  rejected fields          9     4
  medium 20% sample        2     0
  published               13     1

===== pages20 (answer_key_clean.csv) =====
                   accuracy       coverage    filled  rej  high  med  low review publish  unseen  near
monitors      92% (71/77)    85% (71/84)   61/70      5     5   46   10     10       0       0     0
headphones    89% (17/19)    77% (17/22)   28/35      0     3   20    5      4       3       2     0
bookcases     67% (6/9)    22% (6/27)   12/40      3     0    8    4      4       4       0     2
apparel       81% (26/32)    68% (26/38)   34/40      3     9   18    7      6       2       0     0
furniture     83% (19/23)    68% (19/28)   29/35      0     2    8   19      5       2       0     1
all           87% (139/160)    70% (139/199)  164/220    11    19  100   45     29      11       2     3

calibration (right / graded, per confidence level):
  monitors   high 5/5 (100%)   medium 52/54 (96%)   low 14/18 (78%)
  headphones high 3/3 (100%)   medium 11/13 (85%)   low 3/3 (100%)
  bookcases  high -   medium 5/5 (100%)   low 1/4 (25%)
  apparel    high 9/9 (100%)   medium 15/18 (83%)   low 2/5 (40%)
  furniture  high 2/2 (100%)   medium 6/7 (86%)   low 11/14 (79%)
  all        high 19/19 (100%)   medium 89/97 (92%)   low 31/44 (70%)

review by main reason (products, with a wrong value):
  a low value             22    10
  rejected fields          3     2
  conflict or partial      1     0
  medium 20% sample        3     0
  published               11     1

===== pages20 (answer_key_clean.csv) =====
                   accuracy       coverage    filled  rej  high  med  low review publish  unseen  near
monitors      92% (71/77)    85% (71/84)   61/70      5     5   46   10     10       0       0     0
headphones    89% (17/19)    77% (17/22)   28/35      0     3   20    5      4       3       2     0
bookcases     67% (6/9)    22% (6/27)   12/40      3     0    8    4      4       4       0     2
apparel       81% (26/32)    68% (26/38)   34/40      3     9   18    7      6       2       0     0
furniture     83% (19/23)    68% (19/28)   29/35      0     2    8   19      5       2       0     1
all           87% (139/160)    70% (139/199)  164/220    11    19  100   45     29      11       2     3

calibration (right / graded, per confidence level):
  monitors   high 5/5 (100%)   medium 52/54 (96%)   low 14/18 (78%)
  headphones high 3/3 (100%)   medium 11/13 (85%)   low 3/3 (100%)
  bookcases  high -   medium 5/5 (100%)   low 1/4 (25%)
  apparel    high 9/9 (100%)   medium 15/18 (83%)   low 2/5 (40%)
  furniture  high 2/2 (100%)   medium 6/7 (86%)   low 11/14 (79%)
  all        high 19/19 (100%)   medium 89/97 (92%)   low 31/44 (70%)

review by main reason (products, with a wrong value):
  a low value             22    10
  rejected fields          3     2
  conflict or partial      1     0
  medium 20% sample        3     0
  published               11     1

===== pages20C (answer_key_clean.csv) =====
                   accuracy       coverage    filled  rej  high  med  low review publish  unseen  near
monitors      92% (71/77)    85% (71/84)   61/70      5     5   46   10     10       0       0     0
headphones    86% (18/21)    82% (18/22)   30/35      0     3   19    8      5       2       2     0
bookcases     76% (13/17)    48% (13/27)   26/40      6     0    7   19      7       1       0     2
apparel       83% (29/35)    76% (29/38)   37/40      1     9   18   10      7       1       0     0
furniture     83% (19/23)    68% (19/28)   30/35      0     2    9   19      5       2       0     1
all           87% (150/173)    75% (150/199)  184/220    12    19   99   66     34       6       2     3

calibration (right / graded, per confidence level):
  monitors   high 5/5 (100%)   medium 52/54 (96%)   low 14/18 (78%)
  headphones high 3/3 (100%)   medium 10/12 (83%)   low 5/6 (83%)
  bookcases  high -   medium 4/4 (100%)   low 9/13 (69%)
  apparel    high 9/9 (100%)   medium 15/18 (83%)   low 5/8 (62%)
  furniture  high 2/2 (100%)   medium 6/7 (86%)   low 11/14 (79%)
  all        high 19/19 (100%)   medium 87/95 (92%)   low 44/59 (75%)

review by main reason (products, with a wrong value):
  a low value             29    12
  rejected fields          2     1
  conflict or partial      1     0
  medium 20% sample        2     0
  published                6     1

===== pages20X (answer_key_clean.csv) =====
                   accuracy       coverage    filled  rej  high  med  low review publish  unseen  near
monitors      92% (71/77)    85% (71/84)   61/70      5     5   46   10     10       0       0     0
headphones    86% (19/22)    86% (19/22)   32/35      0     3   20    9      5       2       2     0
bookcases     67% (10/15)    37% (10/27)   22/40      5     0    8   14      6       2       0     2
apparel       83% (29/35)    76% (29/38)   37/40      1     9   18   10      7       1       0     0
furniture     83% (20/24)    71% (20/28)   31/35      1     2    9   20      6       1       0     1
all           86% (149/173)    75% (149/199)  183/220    12    19  101   63     34       6       2     3

calibration (right / graded, per confidence level):
  monitors   high 5/5 (100%)   medium 52/54 (96%)   low 14/18 (78%)
  headphones high 3/3 (100%)   medium 11/13 (85%)   low 5/6 (83%)
  bookcases  high -   medium 5/5 (100%)   low 5/10 (50%)
  apparel    high 9/9 (100%)   medium 15/18 (83%)   low 5/8 (62%)
  furniture  high 2/2 (100%)   medium 6/7 (86%)   low 12/15 (80%)
  all        high 19/19 (100%)   medium 89/97 (92%)   low 41/57 (72%)

review by main reason (products, with a wrong value):
  a low value             29    12
  rejected fields          2     1
  conflict or partial      1     0
  medium 20% sample        2     0
  published                6     1
```

# Tables: today, 5 pages, all 20

### 1. Values per category (of the values the key knows)

| Category | Version | Key values | Filled | Right | Wrong | Rejected by our checks | Blank | Coverage | Accuracy |
|---|---|---|---|---|---|---|---|---|---|
| monitors | B, today | 84 | 61 | 58 | 3 | 12 | 11 | 69% | 95% |
| monitors | 5 pages, no stop | 84 | 71 | 66 | 5 | 5 | 8 | 79% | 93% |
| monitors | all 20 | 84 | 77 | 71 | 6 | 2 | 5 | 85% | 92% |
| headphones | B, today | 22 | 16 | 14 | 2 | 1 | 5 | 64% | 88% |
| headphones | 5 pages, no stop | 22 | 16 | 14 | 2 | 1 | 5 | 64% | 88% |
| headphones | all 20 | 22 | 19 | 17 | 2 | 0 | 3 | 77% | 89% |
| bookcases | B, today | 27 | 6 | 5 | 1 | 3 | 18 | 19% | 83% |
| bookcases | 5 pages, no stop | 27 | 6 | 5 | 1 | 3 | 18 | 19% | 83% |
| bookcases | all 20 | 27 | 9 | 6 | 3 | 3 | 15 | 22% | 67% |
| apparel | B, today | 38 | 22 | 18 | 4 | 9 | 7 | 47% | 82% |
| apparel | 5 pages, no stop | 38 | 30 | 25 | 5 | 3 | 5 | 66% | 83% |
| apparel | all 20 | 38 | 32 | 26 | 6 | 3 | 3 | 68% | 81% |
| furniture | B, today | 28 | 19 | 14 | 5 | 2 | 7 | 50% | 74% |
| furniture | 5 pages, no stop | 28 | 21 | 15 | 6 | 2 | 5 | 54% | 71% |
| furniture | all 20 | 28 | 23 | 19 | 4 | 0 | 5 | 68% | 83% |
| all | B, today | 199 | 124 | 109 | 15 | 27 | 48 | 55% | 88% |
| all | 5 pages, no stop | 199 | 144 | 125 | 19 | 14 | 41 | 63% | 87% |
| all | all 20 | 199 | 160 | 139 | 21 | 8 | 31 | 70% | 87% |

### 2. Where filled values came from

| Version | Read from | Filled | Right | Accuracy | Right / filled per category |
|---|---|---|---|---|---|
| B, today | a web page | 116 | 102 | 88% | monitors 56/59, headphones 13/15, bookcases 1/1, apparel 18/22, furniture 14/19 |
| B, today | the seller's title | 8 | 7 | 88% | monitors 2/2, headphones 1/1, bookcases 4/5, apparel 0/0, furniture 0/0 |
| 5 pages, no stop | a web page | 136 | 118 | 87% | monitors 64/69, headphones 13/15, bookcases 1/1, apparel 25/30, furniture 15/21 |
| 5 pages, no stop | the seller's title | 8 | 7 | 88% | monitors 2/2, headphones 1/1, bookcases 4/5, apparel 0/0, furniture 0/0 |
| all 20 | a web page | 152 | 132 | 87% | monitors 69/75, headphones 16/18, bookcases 2/4, apparel 26/32, furniture 19/23 |
| all 20 | the seller's title | 8 | 7 | 88% | monitors 2/2, headphones 1/1, bookcases 4/5, apparel 0/0, furniture 0/0 |

### 3. Confidence: how often each level is right (right / filled)

| Category | Version | High | Medium | Low |
|---|---|---|---|---|
| monitors | B, today | 5/5 (100%) | 49/51 (96%) | 4/5 (80%) |
| monitors | 5 pages, no stop | 6/6 (100%) | 53/55 (96%) | 7/10 (70%) |
| monitors | all 20 | 5/5 (100%) | 52/54 (96%) | 14/18 (78%) |
| headphones | B, today | 2/2 (100%) | 11/13 (85%) | 1/1 (100%) |
| headphones | 5 pages, no stop | 4/4 (100%) | 8/10 (80%) | 2/2 (100%) |
| headphones | all 20 | 3/3 (100%) | 11/13 (85%) | 3/3 (100%) |
| bookcases | B, today | - | 5/5 (100%) | 0/1 (0%) |
| bookcases | 5 pages, no stop | - | 5/5 (100%) | 0/1 (0%) |
| bookcases | all 20 | - | 5/5 (100%) | 1/4 (25%) |
| apparel | B, today | 10/10 (100%) | 5/8 (62%) | 3/4 (75%) |
| apparel | 5 pages, no stop | 9/9 (100%) | 11/14 (79%) | 5/7 (71%) |
| apparel | all 20 | 9/9 (100%) | 15/18 (83%) | 2/5 (40%) |
| furniture | B, today | 2/4 (50%) | 6/8 (75%) | 6/7 (86%) |
| furniture | 5 pages, no stop | 2/2 (100%) | 7/11 (64%) | 6/8 (75%) |
| furniture | all 20 | 2/2 (100%) | 6/7 (86%) | 11/14 (79%) |
| all | B, today | 19/21 (90%) | 76/85 (89%) | 14/18 (78%) |
| all | 5 pages, no stop | 21/21 (100%) | 84/95 (88%) | 20/28 (71%) |
| all | all 20 | 19/19 (100%) | 89/97 (92%) | 31/44 (70%) |

### 4a. Review per category

| Category | Version | Products | To review | of those, with a wrong value | Published | of those, with a wrong value | Wrong values out unseen |
|---|---|---|---|---|---|---|---|
| monitors | B, today | 10 | 10 | 2 | 0 | 0 | 0 |
| monitors | 5 pages, no stop | 10 | 10 | 3 | 0 | 0 | 0 |
| monitors | all 20 | 10 | 10 | 4 | 0 | 0 | 0 |
| headphones | B, today | 7 | 4 | 0 | 3 | 1 | 2 |
| headphones | 5 pages, no stop | 7 | 4 | 0 | 3 | 1 | 2 |
| headphones | all 20 | 7 | 4 | 0 | 3 | 1 | 2 |
| bookcases | B, today | 8 | 3 | 1 | 5 | 0 | 0 |
| bookcases | 5 pages, no stop | 8 | 3 | 1 | 5 | 0 | 0 |
| bookcases | all 20 | 8 | 4 | 2 | 4 | 0 | 0 |
| apparel | B, today | 8 | 4 | 3 | 4 | 0 | 0 |
| apparel | 5 pages, no stop | 8 | 5 | 4 | 3 | 0 | 0 |
| apparel | all 20 | 8 | 6 | 4 | 2 | 0 | 0 |
| furniture | B, today | 7 | 4 | 2 | 3 | 1 | 2 |
| furniture | 5 pages, no stop | 7 | 5 | 3 | 2 | 0 | 0 |
| furniture | all 20 | 7 | 5 | 2 | 2 | 0 | 0 |
| all | B, today | 40 | 25 | 8 | 15 | 2 | 4 |
| all | 5 pages, no stop | 40 | 27 | 11 | 13 | 1 | 2 |
| all | all 20 | 40 | 29 | 12 | 11 | 1 | 2 |

### 4b. Why products went to review (first rule that fires; * = has a wrong value)

| Version | Main reason | Products | With a wrong value | Which (samples only) |
|---|---|---|---|---|
| B, today | a low value | 12 | 4 |  |
| B, today | rejected fields | 10 | 4 |  |
| B, today | medium 20% sample | 3 | 0 | ic-31982624, CH3, CB4 |
| B, today | published | 15 | 2 |  |
| 5 pages, no stop | a low value | 16 | 7 |  |
| 5 pages, no stop | rejected fields | 9 | 4 |  |
| 5 pages, no stop | medium 20% sample | 2 | 0 | ic-31982624, CB4 |
| 5 pages, no stop | published | 13 | 1 |  |
| all 20 | a low value | 22 | 10 |  |
| all 20 | rejected fields | 3 | 2 |  |
| all 20 | conflict or partial | 1 | 0 |  |
| all 20 | medium 20% sample | 3 | 0 | ic-31982624, CH2, CB4 |
| all 20 | published | 11 | 1 |  |

### 5a. Our own pages: from search result to usable page (a third party's copies are in 5d)

| Category | Version | Pages looked at | Skipped: site refuses us or is left alone | Download failed | Downloaded | Rejected: review, list or comparison page | Rejected: not our product (low score) | Rejected: fewer than 2 of our fields | Usable | Usable / downloaded | Products with a usable page of our own |
|---|---|---|---|---|---|---|---|---|---|---|---|
| monitors | B, today | 72 | 14 | 22 | 36 | 3 | 11 | 0 | 22 | 61% | 9 of 10 |
| monitors | 5 pages, no stop | 83 | 14 | 26 | 43 | 4 | 11 | 0 | 28 | 65% | 9 of 10 |
| monitors | all 20 | 147 | 23 | 38 | 86 | 7 | 25 | 0 | 54 | 63% | 9 of 10 |
| headphones | B, today | 60 | 19 | 18 | 23 | 7 | 10 | 0 | 6 | 26% | 6 of 7 |
| headphones | 5 pages, no stop | 68 | 19 | 18 | 31 | 7 | 10 | 0 | 14 | 45% | 6 of 7 |
| headphones | all 20 | 136 | 26 | 39 | 71 | 11 | 28 | 1 | 31 | 44% | 6 of 7 |
| bookcases | B, today | 112 | 31 | 28 | 53 | 12 | 38 | 2 | 1 | 2% | 1 of 8 |
| bookcases | 5 pages, no stop | 112 | 31 | 28 | 53 | 12 | 38 | 2 | 1 | 2% | 1 of 8 |
| bookcases | all 20 | 151 | 37 | 39 | 75 | 21 | 42 | 3 | 9 | 12% | 2 of 8 |
| apparel | B, today | 32 | 10 | 4 | 18 | 0 | 1 | 0 | 17 | 94% | 8 of 8 |
| apparel | 5 pages, no stop | 68 | 13 | 15 | 40 | 0 | 3 | 1 | 36 | 90% | 8 of 8 |
| apparel | all 20 | 157 | 25 | 31 | 101 | 5 | 14 | 3 | 79 | 78% | 8 of 8 |
| furniture | B, today | 69 | 28 | 16 | 25 | 5 | 10 | 0 | 10 | 40% | 6 of 7 |
| furniture | 5 pages, no stop | 86 | 33 | 21 | 32 | 5 | 11 | 0 | 16 | 50% | 6 of 7 |
| furniture | all 20 | 129 | 34 | 32 | 63 | 11 | 18 | 0 | 34 | 54% | 6 of 7 |
| all | B, today | 345 | 102 | 88 | 155 | 27 | 70 | 2 | 56 | 36% | 30 of 40 |
| all | 5 pages, no stop | 417 | 110 | 108 | 199 | 28 | 73 | 3 | 95 | 48% | 30 of 40 |
| all | all 20 | 720 | 145 | 179 | 396 | 55 | 127 | 7 | 207 | 52% | 31 of 40 |

### 5b. Why downloads failed

| Version | Reason | Pages |
|---|---|---|
| B, today | refused, a wall or a bot check | 39 |
| B, today | the site's server failed (500, 502, 503) | 17 |
| B, today | an empty page (a shell that needs a browser) | 11 |
| B, today | page gone (404, 410) | 9 |
| B, today | timed out | 5 |
| B, today | other (address not found, offline) | 4 |
| B, today | certificate error | 2 |
| B, today | connection dropped | 1 |
| 5 pages, no stop | refused, a wall or a bot check | 48 |
| 5 pages, no stop | the site's server failed (500, 502, 503) | 18 |
| 5 pages, no stop | an empty page (a shell that needs a browser) | 15 |
| 5 pages, no stop | page gone (404, 410) | 11 |
| 5 pages, no stop | other (address not found, offline) | 8 |
| 5 pages, no stop | timed out | 5 |
| 5 pages, no stop | certificate error | 2 |
| 5 pages, no stop | connection dropped | 1 |
| all 20 | refused, a wall or a bot check | 81 |
| all 20 | an empty page (a shell that needs a browser) | 27 |
| all 20 | the site's server failed (500, 502, 503) | 27 |
| all 20 | page gone (404, 410) | 22 |
| all 20 | timed out | 10 |
| all 20 | other (address not found, offline) | 9 |
| all 20 | certificate error | 2 |
| all 20 | connection dropped | 1 |

### 5c. The best page per product

| Category | Version | Brand site | Spec page or PDF | Other site | No usable page | Strong match (score 0.8 or more) |
|---|---|---|---|---|---|---|
| monitors | B, today | 3 | 0 | 6 | 1 | 7 |
| monitors | 5 pages, no stop | 3 | 0 | 6 | 1 | 7 |
| monitors | all 20 | 2 | 0 | 7 | 1 | 8 |
| headphones | B, today | 4 | 0 | 2 | 1 | 3 |
| headphones | 5 pages, no stop | 4 | 0 | 2 | 1 | 3 |
| headphones | all 20 | 3 | 0 | 3 | 1 | 4 |
| bookcases | B, today | 0 | 0 | 1 | 7 | 1 |
| bookcases | 5 pages, no stop | 0 | 0 | 1 | 7 | 1 |
| bookcases | all 20 | 0 | 0 | 2 | 6 | 2 |
| apparel | B, today | 7 | 0 | 1 | 0 | 6 |
| apparel | 5 pages, no stop | 7 | 0 | 1 | 0 | 6 |
| apparel | all 20 | 6 | 0 | 2 | 0 | 7 |
| furniture | B, today | 2 | 0 | 4 | 1 | 2 |
| furniture | 5 pages, no stop | 2 | 0 | 4 | 1 | 2 |
| furniture | all 20 | 2 | 0 | 4 | 1 | 3 |
| all | B, today | 16 | 0 | 14 | 10 | 19 |
| all | 5 pages, no stop | 16 | 0 | 14 | 10 | 19 |
| all | all 20 | 13 | 0 | 18 | 9 | 24 |

### 6. The values we did not get right, by cause

| Category | Version | Key values | Right | Not right | No usable page for the product | Blank: no page we read states it | Blank: a page states it, not read | Rejected by our checks: a page states the key's value | Rejected: no page states the key's value | Wrong value filled |
|---|---|---|---|---|---|---|---|---|---|---|
| monitors | B, today | 84 | 58 | 26 | 0 | 2 | 9 | 10 | 2 | 3 |
| monitors | 5 pages, no stop | 84 | 66 | 18 | 0 | 0 | 8 | 5 | 0 | 5 |
| monitors | all 20 | 84 | 71 | 13 | 0 | 0 | 5 | 2 | 0 | 6 |
| headphones | B, today | 22 | 14 | 8 | 3 | 1 | 1 | 0 | 1 | 2 |
| headphones | 5 pages, no stop | 22 | 14 | 8 | 3 | 1 | 1 | 0 | 1 | 2 |
| headphones | all 20 | 22 | 17 | 5 | 3 | 0 | 0 | 0 | 0 | 2 |
| bookcases | B, today | 27 | 5 | 22 | 18 | 0 | 0 | 3 | 0 | 1 |
| bookcases | 5 pages, no stop | 27 | 5 | 22 | 18 | 0 | 0 | 3 | 0 | 1 |
| bookcases | all 20 | 27 | 6 | 21 | 15 | 0 | 0 | 3 | 0 | 3 |
| apparel | B, today | 38 | 18 | 20 | 0 | 6 | 1 | 3 | 6 | 4 |
| apparel | 5 pages, no stop | 38 | 25 | 13 | 0 | 4 | 1 | 0 | 3 | 5 |
| apparel | all 20 | 38 | 26 | 12 | 0 | 3 | 0 | 0 | 3 | 6 |
| furniture | B, today | 28 | 14 | 14 | 5 | 0 | 2 | 0 | 2 | 5 |
| furniture | 5 pages, no stop | 28 | 15 | 13 | 5 | 0 | 0 | 0 | 2 | 6 |
| furniture | all 20 | 28 | 19 | 9 | 5 | 0 | 0 | 0 | 0 | 4 |
| all | B, today | 199 | 109 | 90 | 26 | 9 | 13 | 16 | 11 | 15 |
| all | 5 pages, no stop | 199 | 125 | 74 | 26 | 5 | 10 | 8 | 6 | 19 |
| all | all 20 | 199 | 139 | 60 | 23 | 3 | 5 | 5 | 3 | 21 |

### 6b. Which values (rough search; check before acting on one)

- **5 pages, no stop, blank not on page** (5): wearing_style 1, material 1, material_percent 1, fit 1, care 1
  - CH7 wearing_style; CA2 material; CA2 material_percent; CA3 fit; CA7 care
- **5 pages, no stop, blank on page** (10): ports 5, dimensions 2, color 1, connection 1, closure 1
  - ic-120589481 color; ic-121567893 ports:DP; ic-121567893 ports:Audio; ic-121567893 dimensions; ic-131625192 ports:USB-C; ic-18639109 ports:VGA; ic-88696494 ports:Audio; ic-88696494 dimensions; CH7 connection; CA2 closure
- **5 pages, no stop, rejected not on page** (6): care 2, wearing_style 1, closure 1, height 1, depth 1
  - CH4 wearing_style; CA1 closure; CA2 care; CA5 care; CF2 height; CF2 depth
- **5 pages, no stop, rejected on page** (8): ports 2, dimensions 2, color 1, width 1, height 1, depth 1
  - ic-131625192 ports:HDMI; ic-131625192 ports:DP; ic-131625192 dimensions; ic-18639109 color; ic-89384008 dimensions; CB3 width; CB3 height; CB3 depth
- **B, today, blank not on page** (9): material 2, material_percent 2, color 1, ports 1, wearing_style 1, fit 1, care 1
  - ic-120589481 color; ic-120589481 ports:Audio; CH7 wearing_style; CA2 material; CA2 material_percent; CA3 material; CA3 material_percent; CA3 fit; CA7 care
- **B, today, blank on page** (13): ports 6, dimensions 3, connection 1, closure 1, height 1, weight 1
  - ic-120589481 ports:USB-C; ic-120589481 dimensions; ic-121567893 ports:DP; ic-121567893 ports:Audio; ic-121567893 dimensions; ic-131625192 ports:USB-C; ic-18639109 ports:VGA; ic-88696494 ports:Audio; ic-88696494 dimensions; CH7 connection; CA2 closure; CF4 height; CF4 weight
- **B, today, rejected not on page** (11): care 3, closure 2, color 1, ports 1, wearing_style 1, fit 1, height 1, depth 1
  - ic-37882587 color; ic-37882587 ports:Audio; CH4 wearing_style; CA1 closure; CA2 fit; CA2 care; CA3 care; CA4 closure; CA5 care; CF2 height; CF2 depth
- **B, today, rejected on page** (16): ports 6, dimensions 3, material_percent 2, color 1, width 1, height 1, depth 1, closure 1
  - ic-120589481 ports:HDMI; ic-120589481 ports:DP; ic-131625192 ports:HDMI; ic-131625192 ports:DP; ic-131625192 dimensions; ic-18639109 color; ic-37882587 ports:USB-A; ic-37882587 ports:VGA; ic-37882587 dimensions; ic-89384008 dimensions; CB3 width; CB3 height; CB3 depth; CA1 material_percent; CA3 closure; CA4 material_percent
- **all 20, blank not on page** (3): material 1, material_percent 1, fit 1
  - CA2 material; CA2 material_percent; CA3 fit
- **all 20, blank on page** (5): ports 3, dimensions 2
  - ic-121567893 ports:DP; ic-121567893 ports:Audio; ic-121567893 dimensions; ic-18639109 ports:VGA; ic-88696494 dimensions
- **all 20, rejected not on page** (3): care 3
  - CA2 care; CA5 care; CA7 care
- **all 20, rejected on page** (5): dimensions 1, color 1, width 1, height 1, depth 1
  - ic-131625192 dimensions; ic-18639109 color; CB3 width; CB3 height; CB3 depth

### 8. Each run against the one before it (values)

| From -> to | Category | Right values gained | Right values lost | Net | New wrong values | Wrong values gone |
|---|---|---|---|---|---|---|
| B, today -> 5 pages, no stop | monitors | 8 | 0 | 8 | 2 | 0 |
| B, today -> 5 pages, no stop | headphones | 0 | 0 | 0 | 0 | 0 |
| B, today -> 5 pages, no stop | bookcases | 0 | 0 | 0 | 0 | 0 |
| B, today -> 5 pages, no stop | apparel | 7 | 0 | 7 | 1 | 0 |
| B, today -> 5 pages, no stop | furniture | 1 | 0 | 1 | 1 | 0 |
| B, today -> 5 pages, no stop | all | 16 | 0 | 16 | 4 | 0 |
| 5 pages, no stop -> all 20 | monitors | 5 | 0 | 5 | 2 | 1 |
| 5 pages, no stop -> all 20 | headphones | 3 | 0 | 3 | 0 | 0 |
| 5 pages, no stop -> all 20 | bookcases | 1 | 0 | 1 | 2 | 0 |
| 5 pages, no stop -> all 20 | apparel | 2 | 1 | 1 | 2 | 1 |
| 5 pages, no stop -> all 20 | furniture | 4 | 0 | 4 | 0 | 2 |
| 5 pages, no stop -> all 20 | all | 15 | 1 | 14 | 6 | 4 |

### 9. Cost per product (seconds are left out: the runs share saved pages and model answers, so their times say which run went first, not what a version costs)

| Version | Products | Searches needed (1 credit each, with nothing saved) | Pages that cost a page | Copies read |
|---|---|---|---|---|
| B, today | 40 | 1.4 | 4.0 | 0.0 |
| 5 pages, no stop | 40 | 1.4 | 5.2 | 0.0 |
| all 20 | 40 | 1.3 | 10.6 | 0.0 |

# Tables: all 20, plus copies, plus extracted pages

### 1. Values per category (of the values the key knows)

| Category | Version | Key values | Filled | Right | Wrong | Rejected by our checks | Blank | Coverage | Accuracy |
|---|---|---|---|---|---|---|---|---|---|
| monitors | All 20 | 84 | 77 | 71 | 6 | 2 | 5 | 85% | 92% |
| monitors | plus saved copies | 84 | 77 | 71 | 6 | 2 | 5 | 85% | 92% |
| monitors | plus extracted pages | 84 | 77 | 71 | 6 | 2 | 5 | 85% | 92% |
| headphones | All 20 | 22 | 19 | 17 | 2 | 0 | 3 | 77% | 89% |
| headphones | plus saved copies | 22 | 21 | 18 | 3 | 0 | 1 | 82% | 86% |
| headphones | plus extracted pages | 22 | 22 | 19 | 3 | 0 | 0 | 86% | 86% |
| bookcases | All 20 | 27 | 9 | 6 | 3 | 3 | 15 | 22% | 67% |
| bookcases | plus saved copies | 27 | 17 | 13 | 4 | 4 | 6 | 48% | 76% |
| bookcases | plus extracted pages | 27 | 15 | 10 | 5 | 5 | 7 | 37% | 67% |
| apparel | All 20 | 38 | 32 | 26 | 6 | 3 | 3 | 68% | 81% |
| apparel | plus saved copies | 38 | 35 | 29 | 6 | 1 | 2 | 76% | 83% |
| apparel | plus extracted pages | 38 | 35 | 29 | 6 | 1 | 2 | 76% | 83% |
| furniture | All 20 | 28 | 23 | 19 | 4 | 0 | 5 | 68% | 83% |
| furniture | plus saved copies | 28 | 23 | 19 | 4 | 0 | 5 | 68% | 83% |
| furniture | plus extracted pages | 28 | 24 | 20 | 4 | 1 | 3 | 71% | 83% |
| all | All 20 | 199 | 160 | 139 | 21 | 8 | 31 | 70% | 87% |
| all | plus saved copies | 199 | 173 | 150 | 23 | 7 | 19 | 75% | 87% |
| all | plus extracted pages | 199 | 173 | 149 | 24 | 9 | 17 | 75% | 86% |

### 2. Where filled values came from

| Version | Read from | Filled | Right | Accuracy | Right / filled per category |
|---|---|---|---|---|---|
| All 20 | a web page | 152 | 132 | 87% | monitors 69/75, headphones 16/18, bookcases 2/4, apparel 26/32, furniture 19/23 |
| All 20 | the seller's title | 8 | 7 | 88% | monitors 2/2, headphones 1/1, bookcases 4/5, apparel 0/0, furniture 0/0 |
| plus saved copies | a web page | 169 | 146 | 86% | monitors 69/75, headphones 18/21, bookcases 11/15, apparel 29/35, furniture 19/23 |
| plus saved copies | the seller's title | 4 | 4 | 100% | monitors 2/2, headphones 0/0, bookcases 2/2, apparel 0/0, furniture 0/0 |
| plus extracted pages | a web page | 169 | 145 | 86% | monitors 69/75, headphones 19/22, bookcases 8/13, apparel 29/35, furniture 20/24 |
| plus extracted pages | the seller's title | 4 | 4 | 100% | monitors 2/2, headphones 0/0, bookcases 2/2, apparel 0/0, furniture 0/0 |

### 3. Confidence: how often each level is right (right / filled)

| Category | Version | High | Medium | Low |
|---|---|---|---|---|
| monitors | All 20 | 5/5 (100%) | 52/54 (96%) | 14/18 (78%) |
| monitors | plus saved copies | 5/5 (100%) | 52/54 (96%) | 14/18 (78%) |
| monitors | plus extracted pages | 5/5 (100%) | 52/54 (96%) | 14/18 (78%) |
| headphones | All 20 | 3/3 (100%) | 11/13 (85%) | 3/3 (100%) |
| headphones | plus saved copies | 3/3 (100%) | 10/12 (83%) | 5/6 (83%) |
| headphones | plus extracted pages | 3/3 (100%) | 11/13 (85%) | 5/6 (83%) |
| bookcases | All 20 | - | 5/5 (100%) | 1/4 (25%) |
| bookcases | plus saved copies | - | 4/4 (100%) | 9/13 (69%) |
| bookcases | plus extracted pages | - | 5/5 (100%) | 5/10 (50%) |
| apparel | All 20 | 9/9 (100%) | 15/18 (83%) | 2/5 (40%) |
| apparel | plus saved copies | 9/9 (100%) | 15/18 (83%) | 5/8 (62%) |
| apparel | plus extracted pages | 9/9 (100%) | 15/18 (83%) | 5/8 (62%) |
| furniture | All 20 | 2/2 (100%) | 6/7 (86%) | 11/14 (79%) |
| furniture | plus saved copies | 2/2 (100%) | 6/7 (86%) | 11/14 (79%) |
| furniture | plus extracted pages | 2/2 (100%) | 6/7 (86%) | 12/15 (80%) |
| all | All 20 | 19/19 (100%) | 89/97 (92%) | 31/44 (70%) |
| all | plus saved copies | 19/19 (100%) | 87/95 (92%) | 44/59 (75%) |
| all | plus extracted pages | 19/19 (100%) | 89/97 (92%) | 41/57 (72%) |

### 4a. Review per category

| Category | Version | Products | To review | of those, with a wrong value | Published | of those, with a wrong value | Wrong values out unseen |
|---|---|---|---|---|---|---|---|
| monitors | All 20 | 10 | 10 | 4 | 0 | 0 | 0 |
| monitors | plus saved copies | 10 | 10 | 4 | 0 | 0 | 0 |
| monitors | plus extracted pages | 10 | 10 | 4 | 0 | 0 | 0 |
| headphones | All 20 | 7 | 4 | 0 | 3 | 1 | 2 |
| headphones | plus saved copies | 7 | 5 | 1 | 2 | 1 | 2 |
| headphones | plus extracted pages | 7 | 5 | 1 | 2 | 1 | 2 |
| bookcases | All 20 | 8 | 4 | 2 | 4 | 0 | 0 |
| bookcases | plus saved copies | 8 | 7 | 2 | 1 | 0 | 0 |
| bookcases | plus extracted pages | 8 | 6 | 2 | 2 | 0 | 0 |
| apparel | All 20 | 8 | 6 | 4 | 2 | 0 | 0 |
| apparel | plus saved copies | 8 | 7 | 4 | 1 | 0 | 0 |
| apparel | plus extracted pages | 8 | 7 | 4 | 1 | 0 | 0 |
| furniture | All 20 | 7 | 5 | 2 | 2 | 0 | 0 |
| furniture | plus saved copies | 7 | 5 | 2 | 2 | 0 | 0 |
| furniture | plus extracted pages | 7 | 6 | 2 | 1 | 0 | 0 |
| all | All 20 | 40 | 29 | 12 | 11 | 1 | 2 |
| all | plus saved copies | 40 | 34 | 13 | 6 | 1 | 2 |
| all | plus extracted pages | 40 | 34 | 13 | 6 | 1 | 2 |

### 4b. Why products went to review (first rule that fires; * = has a wrong value)

| Version | Main reason | Products | With a wrong value | Which (samples only) |
|---|---|---|---|---|
| All 20 | a low value | 22 | 10 |  |
| All 20 | rejected fields | 3 | 2 |  |
| All 20 | conflict or partial | 1 | 0 |  |
| All 20 | medium 20% sample | 3 | 0 | ic-31982624, CH2, CB4 |
| All 20 | published | 11 | 1 |  |
| plus saved copies | a low value | 29 | 12 |  |
| plus saved copies | rejected fields | 2 | 1 |  |
| plus saved copies | conflict or partial | 1 | 0 |  |
| plus saved copies | medium 20% sample | 2 | 0 | ic-31982624, CH2 |
| plus saved copies | published | 6 | 1 |  |
| plus extracted pages | a low value | 29 | 12 |  |
| plus extracted pages | rejected fields | 2 | 1 |  |
| plus extracted pages | conflict or partial | 1 | 0 |  |
| plus extracted pages | medium 20% sample | 2 | 0 | ic-31982624, CB4 |
| plus extracted pages | published | 6 | 1 |  |

### 5a. Our own pages: from search result to usable page (a third party's copies are in 5d)

| Category | Version | Pages looked at | Skipped: site refuses us or is left alone | Download failed | Downloaded | Rejected: review, list or comparison page | Rejected: not our product (low score) | Rejected: fewer than 2 of our fields | Usable | Usable / downloaded | Products with a usable page of our own |
|---|---|---|---|---|---|---|---|---|---|---|---|
| monitors | All 20 | 147 | 23 | 38 | 86 | 7 | 25 | 0 | 54 | 63% | 9 of 10 |
| monitors | plus saved copies | 147 | 23 | 38 | 86 | 7 | 25 | 0 | 54 | 63% | 9 of 10 |
| monitors | plus extracted pages | 147 | 23 | 38 | 86 | 7 | 25 | 0 | 54 | 63% | 9 of 10 |
| headphones | All 20 | 136 | 26 | 39 | 71 | 11 | 28 | 1 | 31 | 44% | 6 of 7 |
| headphones | plus saved copies | 136 | 26 | 39 | 71 | 11 | 28 | 1 | 31 | 44% | 6 of 7 |
| headphones | plus extracted pages | 136 | 26 | 39 | 71 | 11 | 28 | 1 | 31 | 44% | 6 of 7 |
| bookcases | All 20 | 151 | 37 | 39 | 75 | 21 | 42 | 3 | 9 | 12% | 2 of 8 |
| bookcases | plus saved copies | 151 | 37 | 39 | 75 | 21 | 42 | 3 | 9 | 12% | 2 of 8 |
| bookcases | plus extracted pages | 151 | 37 | 39 | 75 | 21 | 42 | 3 | 9 | 12% | 2 of 8 |
| apparel | All 20 | 157 | 25 | 31 | 101 | 5 | 14 | 3 | 79 | 78% | 8 of 8 |
| apparel | plus saved copies | 157 | 25 | 31 | 101 | 5 | 14 | 3 | 79 | 78% | 8 of 8 |
| apparel | plus extracted pages | 157 | 25 | 31 | 101 | 5 | 14 | 3 | 79 | 78% | 8 of 8 |
| furniture | All 20 | 129 | 34 | 32 | 63 | 11 | 18 | 0 | 34 | 54% | 6 of 7 |
| furniture | plus saved copies | 129 | 34 | 32 | 63 | 11 | 18 | 0 | 34 | 54% | 6 of 7 |
| furniture | plus extracted pages | 129 | 34 | 32 | 63 | 11 | 18 | 0 | 34 | 54% | 6 of 7 |
| all | All 20 | 720 | 145 | 179 | 396 | 55 | 127 | 7 | 207 | 52% | 31 of 40 |
| all | plus saved copies | 720 | 145 | 179 | 396 | 55 | 127 | 7 | 207 | 52% | 31 of 40 |
| all | plus extracted pages | 720 | 145 | 179 | 396 | 55 | 127 | 7 | 207 | 52% | 31 of 40 |

### 5b. Why downloads failed

| Version | Reason | Pages |
|---|---|---|
| All 20 | refused, a wall or a bot check | 81 |
| All 20 | an empty page (a shell that needs a browser) | 27 |
| All 20 | the site's server failed (500, 502, 503) | 27 |
| All 20 | page gone (404, 410) | 22 |
| All 20 | timed out | 10 |
| All 20 | other (address not found, offline) | 9 |
| All 20 | certificate error | 2 |
| All 20 | connection dropped | 1 |
| plus saved copies | refused, a wall or a bot check | 81 |
| plus saved copies | an empty page (a shell that needs a browser) | 27 |
| plus saved copies | the site's server failed (500, 502, 503) | 27 |
| plus saved copies | page gone (404, 410) | 22 |
| plus saved copies | timed out | 10 |
| plus saved copies | other (address not found, offline) | 9 |
| plus saved copies | certificate error | 2 |
| plus saved copies | connection dropped | 1 |
| plus extracted pages | refused, a wall or a bot check | 81 |
| plus extracted pages | an empty page (a shell that needs a browser) | 27 |
| plus extracted pages | the site's server failed (500, 502, 503) | 27 |
| plus extracted pages | page gone (404, 410) | 22 |
| plus extracted pages | timed out | 10 |
| plus extracted pages | other (address not found, offline) | 9 |
| plus extracted pages | certificate error | 2 |
| plus extracted pages | connection dropped | 1 |

### 5d. A third party's copies (test only): read of judged, by why we had no page of our own

| Category | Version | Copies read of copies judged | The site refuses us | A wall or an empty page, site left alone for the product | The download failed (time-out, error, page gone) | Products whose only usable pages are copies |
|---|---|---|---|---|---|---|
| monitors | plus saved copies | 13 of 29 | 8 of 17 | 2 of 6 | 3 of 6 | 0 |
| headphones | plus saved copies | 16 of 27 | 6 of 11 | 8 of 11 | 2 of 5 | 1 |
| bookcases | plus saved copies | 16 of 44 | 5 of 15 | 5 of 12 | 6 of 17 | 5 |
| apparel | plus saved copies | 19 of 33 | 8 of 18 | 8 of 11 | 3 of 4 | 0 |
| furniture | plus saved copies | 6 of 24 | 0 of 12 | 6 of 12 | 0 of 0 | 0 |
| all | plus saved copies | 70 of 157 | 27 of 73 | 29 of 52 | 14 of 32 | 6 |
| monitors | plus extracted pages | 13 of 29 | 9 of 17 | 1 of 6 | 3 of 6 | 0 |
| headphones | plus extracted pages | 16 of 27 | 6 of 11 | 8 of 11 | 2 of 5 | 1 |
| bookcases | plus extracted pages | 13 of 40 | 4 of 15 | 4 of 8 | 5 of 17 | 4 |
| apparel | plus extracted pages | 21 of 31 | 8 of 16 | 10 of 11 | 3 of 4 | 0 |
| furniture | plus extracted pages | 7 of 24 | 1 of 12 | 6 of 12 | 0 of 0 | 1 |
| all | plus extracted pages | 70 of 151 | 28 of 71 | 29 of 48 | 13 of 32 | 6 |

### 5c. The best page per product

| Category | Version | Brand site | Spec page or PDF | Other site | No usable page | Strong match (score 0.8 or more) |
|---|---|---|---|---|---|---|
| monitors | All 20 | 2 | 0 | 7 | 1 | 8 |
| monitors | plus saved copies | 2 | 0 | 7 | 1 | 8 |
| monitors | plus extracted pages | 2 | 0 | 7 | 1 | 8 |
| headphones | All 20 | 3 | 0 | 3 | 1 | 4 |
| headphones | plus saved copies | 3 | 0 | 4 | 0 | 5 |
| headphones | plus extracted pages | 3 | 0 | 4 | 0 | 5 |
| bookcases | All 20 | 0 | 0 | 2 | 6 | 2 |
| bookcases | plus saved copies | 0 | 0 | 7 | 1 | 5 |
| bookcases | plus extracted pages | 0 | 0 | 6 | 2 | 5 |
| apparel | All 20 | 6 | 0 | 2 | 0 | 7 |
| apparel | plus saved copies | 6 | 0 | 2 | 0 | 7 |
| apparel | plus extracted pages | 6 | 0 | 2 | 0 | 7 |
| furniture | All 20 | 2 | 0 | 4 | 1 | 3 |
| furniture | plus saved copies | 2 | 0 | 4 | 1 | 3 |
| furniture | plus extracted pages | 2 | 0 | 5 | 0 | 3 |
| all | All 20 | 13 | 0 | 18 | 9 | 24 |
| all | plus saved copies | 13 | 0 | 24 | 3 | 28 |
| all | plus extracted pages | 13 | 0 | 24 | 3 | 28 |

### 6. The values we did not get right, by cause

| Category | Version | Key values | Right | Not right | No usable page for the product | Blank: no page we read states it | Blank: a page states it, not read | Rejected by our checks: a page states the key's value | Rejected: no page states the key's value | Wrong value filled |
|---|---|---|---|---|---|---|---|---|---|---|
| monitors | All 20 | 84 | 71 | 13 | 0 | 0 | 5 | 2 | 0 | 6 |
| monitors | plus saved copies | 84 | 71 | 13 | 0 | 0 | 5 | 2 | 0 | 6 |
| monitors | plus extracted pages | 84 | 71 | 13 | 0 | 0 | 5 | 2 | 0 | 6 |
| headphones | All 20 | 22 | 17 | 5 | 3 | 0 | 0 | 0 | 0 | 2 |
| headphones | plus saved copies | 22 | 18 | 4 | 0 | 1 | 0 | 0 | 0 | 3 |
| headphones | plus extracted pages | 22 | 19 | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| bookcases | All 20 | 27 | 6 | 21 | 15 | 0 | 0 | 3 | 0 | 3 |
| bookcases | plus saved copies | 27 | 13 | 14 | 4 | 1 | 1 | 3 | 1 | 4 |
| bookcases | plus extracted pages | 27 | 10 | 17 | 4 | 2 | 1 | 5 | 0 | 5 |
| apparel | All 20 | 38 | 26 | 12 | 0 | 3 | 0 | 0 | 3 | 6 |
| apparel | plus saved copies | 38 | 29 | 9 | 0 | 2 | 0 | 0 | 1 | 6 |
| apparel | plus extracted pages | 38 | 29 | 9 | 0 | 2 | 0 | 0 | 1 | 6 |
| furniture | All 20 | 28 | 19 | 9 | 5 | 0 | 0 | 0 | 0 | 4 |
| furniture | plus saved copies | 28 | 19 | 9 | 5 | 0 | 0 | 0 | 0 | 4 |
| furniture | plus extracted pages | 28 | 20 | 8 | 0 | 3 | 0 | 0 | 1 | 4 |
| all | All 20 | 199 | 139 | 60 | 23 | 3 | 5 | 5 | 3 | 21 |
| all | plus saved copies | 199 | 150 | 49 | 9 | 4 | 6 | 5 | 2 | 23 |
| all | plus extracted pages | 199 | 149 | 50 | 4 | 7 | 6 | 7 | 2 | 24 |

### 6b. Which values (rough search; check before acting on one)

- **All 20, blank not on page** (3): material 1, material_percent 1, fit 1
  - CA2 material; CA2 material_percent; CA3 fit
- **All 20, blank on page** (5): ports 3, dimensions 2
  - ic-121567893 ports:DP; ic-121567893 ports:Audio; ic-121567893 dimensions; ic-18639109 ports:VGA; ic-88696494 dimensions
- **All 20, rejected not on page** (3): care 3
  - CA2 care; CA5 care; CA7 care
- **All 20, rejected on page** (5): dimensions 1, color 1, width 1, height 1, depth 1
  - ic-131625192 dimensions; ic-18639109 color; CB3 width; CB3 height; CB3 depth
- **plus extracted pages, blank not on page** (7): width 2, depth 2, material 1, material_percent 1, height 1
  - CB2 width; CB2 depth; CA2 material; CA2 material_percent; CF3 width; CF3 height; CF3 depth
- **plus extracted pages, blank on page** (6): ports 3, dimensions 2, shelves 1
  - ic-121567893 ports:DP; ic-121567893 ports:Audio; ic-121567893 dimensions; ic-18639109 ports:VGA; ic-88696494 dimensions; CB2 shelves
- **plus extracted pages, rejected not on page** (2): care 1, weight 1
  - CA2 care; CF3 weight
- **plus extracted pages, rejected on page** (7): width 2, height 2, dimensions 1, color 1, depth 1
  - ic-131625192 dimensions; ic-18639109 color; CB3 width; CB3 height; CB3 depth; CB7 width; CB7 height
- **plus saved copies, blank not on page** (4): noise_cancelling 1, depth 1, material 1, material_percent 1
  - CH5 noise_cancelling; CB2 depth; CA2 material; CA2 material_percent
- **plus saved copies, blank on page** (6): ports 3, dimensions 2, width 1
  - ic-121567893 ports:DP; ic-121567893 ports:Audio; ic-121567893 dimensions; ic-18639109 ports:VGA; ic-88696494 dimensions; CB2 width
- **plus saved copies, rejected not on page** (2): shelves 1, care 1
  - CB7 shelves; CA2 care
- **plus saved copies, rejected on page** (5): dimensions 1, color 1, width 1, height 1, depth 1
  - ic-131625192 dimensions; ic-18639109 color; CB3 width; CB3 height; CB3 depth

### 8. Each run against the one before it (values)

| From -> to | Category | Right values gained | Right values lost | Net | New wrong values | Wrong values gone |
|---|---|---|---|---|---|---|
| All 20 -> plus saved copies | monitors | 0 | 0 | 0 | 0 | 0 |
| All 20 -> plus saved copies | headphones | 1 | 0 | 1 | 1 | 0 |
| All 20 -> plus saved copies | bookcases | 7 | 0 | 7 | 1 | 0 |
| All 20 -> plus saved copies | apparel | 3 | 0 | 3 | 0 | 0 |
| All 20 -> plus saved copies | furniture | 0 | 0 | 0 | 0 | 0 |
| All 20 -> plus saved copies | all | 11 | 0 | 11 | 2 | 0 |
| plus saved copies -> plus extracted pages | monitors | 0 | 0 | 0 | 0 | 0 |
| plus saved copies -> plus extracted pages | headphones | 1 | 0 | 1 | 0 | 0 |
| plus saved copies -> plus extracted pages | bookcases | 1 | 4 | -3 | 1 | 0 |
| plus saved copies -> plus extracted pages | apparel | 0 | 0 | 0 | 0 | 0 |
| plus saved copies -> plus extracted pages | furniture | 1 | 0 | 1 | 0 | 0 |
| plus saved copies -> plus extracted pages | all | 3 | 4 | -1 | 1 | 0 |

### 9. Cost per product (seconds are left out: the runs share saved pages and model answers, so their times say which run went first, not what a version costs)

| Version | Products | Searches needed (1 credit each, with nothing saved) | Pages that cost a page | Copies read |
|---|---|---|---|---|
| All 20 | 40 | 1.3 | 10.6 | 0.0 |
| plus saved copies | 40 | 1.3 | 10.6 | 1.8 |
| plus extracted pages | 40 | 1.3 | 10.6 | 1.8 |

# Agreement between sites (2026-12-27, saved answers only, no credits)
All 20 results, 130 filled and graded values (ports left out). Sites count once, however many of their pages were read.

| Sites that give our value | Nobody disagrees | Someone disagrees |
|---|---|---|
| 3 or more | 61 of 61 right (100%) | 8 of 9 |
| 2 | 6 of 8 | 2 of 3 |
| 1 | 21 of 27 (78%) | 6 of 13 (46%) |
| 0 (from the seller's title or text) | 8 of 9 | - |

- **Agreement is a strong signal for how sure we can be.** Majority voting barely changes which value is picked: 5 gained, 3 lost.
- Not built. Proposal for VR: 3 or more sites agree and none disagrees: high, no review. One site alone, or a disagreement: low, reviewed.
- Found on these products; to be checked on the 85 earlier ones.

# Five products side by side (2026-12-27)
Right values of the graded fields (ports counted as one field). Every spec listed by the local model from the usable pages; a value not found word for word on the page was dropped.

| Product | Today's rules | All 20 results | Agent | Usable pages | Different spec names on them |
|---|---|---|---|---|---|
| Lenovo T34WD-40 monitor | 5 of 7 | 5 of 7 | 5 of 7 | 6 | 148 |
| Fairphone Fairbuds XL | 4 of 4 | 4 of 4 | 3 of 4 | 11 | 214 |
| Birlea 5 tier bookcase | 1 of 4 | 1 of 4 | 1 of 4 | 1 | 4 |
| Helly Hansen jacket | 0 of 5 | 4 of 5 | 5 of 5 | 6 | 65 |
| Stokke Tripp Trapp chair | 5 of 5 | 5 of 5 | 5 of 5 | 6 | 59 |

- The web states far more than we ask for, but under many names: most names appear on one page only (colour and color, weight and chair weight and product weight). Open columns need name matching first.
- Good open columns are the ones several pages state: monitors brightness, contrast, response time, aspect ratio; headphones impedance, frequency response, battery capacity, charging time, warranty; high chair maximum load, warranty.
- 703 seconds for 30 pages: about 23 seconds a page.

# Tavily's terms on stored page text (read 2026-12-27; background, not legal advice)
Platform Terms (May 4, 2026) and Acceptable Use Policy (October 21, 2026): nothing clearly allows or forbids putting specs from the returned page text into a catalog, or storing them. The customer carries the rights risk (Platform 6.4, 12, 13.2; AUP 5). AUP section 2 limits automated extraction and storing "except as expressly permitted". Sites that block crawlers are not mentioned. So copies stay test-only (D124); shipping them needs a written answer from Tavily or a lawyer.

# The 23 wrong values by cause (all 20 results plus copies; read by hand 2026-12-27)
| Cause | Values | Examples |
|---|---|---|
| The page was another product or another version | 10 | Pendleton's cotton shirt for the wool one; a cushion's size on Fermob's chair page; a 12-inch Mainstays shelf; other Acer and Philips versions |
| The right value was on other pages, and our rule picked the wrong one | 7 | HAY bookcase: 5 sites say 85.5 cm, we took one page's 83.8; prAna pants: 4 sites say zip, we took "snap button" |
| Port counts | 3 | USB-C 2 for 1, DisplayPort 1 for 2 |
| The reader took the wrong sentence | 2 | "What is noise cancelling?" from a help text read as yes |
| A missing unit | 1 | 521.8 mm read as cm |

About 17 of the 23 are one question: is this page our exact product, and whom do we believe when pages disagree. No cause is tied to one category.

# "Read all results" checked on the 85 earlier products (2026-12-27; saved searches, no credits, no copies)
| | Up to 5 pages, early stop | All results |
|---|---|---|
| The 45 newer products: coverage, accuracy | 58% (159 of 276), 87% | 63% (174), 82% |
| The 40 older products: coverage, accuracy | 81% (185 of 229), 96% | 88% (201), 96% |
| All 85: coverage | 68% (344 of 505) | 74% (375) |

The 40 older: tshirts 77% to 94%, monitors 78% to 87%, headphones 91% to 94%, bookcases 80% to 78%; wrong values 7 to 8. Guesses for the gain: VR over 10 points, Claude 5 to 10; it is 5 and 7, 6 on all 85.

**The agreement rule on the 85 (D137's bar, set before the result): passed.** Values that 3 or more sites give and none disputes: 148 of 150 right (99%); the 2 misses are one bookcase's sizes, 1 cm off. That group is 43% of all filled values. One site alone and undisputed: 87% right; one site against others: 55%.

Rechecked by a second, separate count in the next session (2026-12-27): all 349 values get the same site counts. The trusted group is 147 or 148 of 150 right, depending on one monitor's screen size (4 sites say 31.5, the key says 32: wrong by the strict rule the 10 test monitors are scored with, right by the half-inch rule). The bar is passed either way. Also seen: 3 or more sites for and someone against, 22 of 22 right; 2 sites and none against, 53 of 56; the trusted group is 49% of filled values on the 45 newer products and 38% on the 40 older.

**The agreement rule in three tiers (D138, VR 2026-12-27).** VR asked why 2 agreeing sites, and 3 or more sites with one against, should go to review: under D137 57% of filled values did. Counted on the 85 (349 filled, graded values; a site family such as amazon.com and amazon.nl counts once):

| Tier | Rule | Right | Share of filled values |
|---|---|---|---|
| Trusted, no review | 3 or more sites give it, the brand's own site does not dispute it | 149 of 150 (99%) | 43% |
| Sampled, 1 in 5 checked | 2 sites give it, nobody disputes | 51 of 55 (93%) | 16% |
| To a person | Everything else | 117 of 144 (81%) | 41% |

- Why 2 sites are sampled and not trusted: 16 of 18 on the 45 newer products and 6 of 8 on the 40 clean-test products, under the 95% bar; 35 of 37 on the 40 older, which we have tuned on.
- The brand's site as a guard: where it disputes our value we are right 14 of 19 times. With 3 or more sites for, it was 5 of 5 (the brand's page listed other sizes or versions).
- Two sites are not always two opinions: one miss was amazon.co.uk and amazon.se, one listing. Shops that copy one supplier feed are not detected (assumption #62).
- The rule was chosen on the products it is scored on. The clean number comes from the test on new products (item 6).

The 45 newer products in detail:

| The 45 newer products | Up to 5 pages, early stop | All results |
|---|---|---|
| Coverage | 58% (159 of 276) | 63% (174) |
| Accuracy | 87% | 82% |
| Wrong values | 24 | 37 |
| Usable pages per product | 1.4 | 4.7 |

- **+5 points coverage, -5 points accuracy.** 20 values gained from blanks; 5 right values turned wrong; 8 new wrong values in fields that were blank. On the 40 clean-test products the gain was 15 points at the same accuracy.
- **Why smaller here:** 36 missing values sit in products with no usable page (their sites refuse us; these searches carry no saved copies), and these products were already squeezed by the 6b fixes.
- Guesses: VR over 10 points; Claude 5 to 10. This half: 5.
- **So more pages need the question "which page and which value do we believe" answered**, or accuracy pays for the coverage.

# Products with no usable page: 18 of 85 (2026-12-27)
9 of the 40 clean-test products and 9 of the 45. Per product on average: about 25 links from the search, 17 pass our title filter, 6 to 9 open, 5 are usable.

Top 5 search links of each of the 18, judged by their titles (approximate):

| What the top 5 show | Products |
|---|---|
| The right page is there, and the site refuses us or the download failed | 9 (Sunspel, Pottery Barn, Mainstays at Walmart, Argos, West Elm, Loaf, Ameriwood, Cotswold, Vida) |
| The right page is not in the top 5 at all | 7 (Reiss, ClosetMaid, Room Essentials, Linon, Baumhaus, Safco, Crate & Barrel) |
| The right page is there, and our title filter dropped it | 2 (Panasonic's own spec page; Dunelm for the Vida bookcase) |

- So for 7 products the search itself is weak (VR's suspicion); for 9 the block is; the filter costs 2.
- **The title filter** (`matching.keep_result`: brand and half of our words in the title, address or snippet) is from the days of 5 pages per product. D135 kept it: "all 20" is really "every result that passes the filter", about 17 of 25. VR expected all 20. **Removing it is on hold (VR, 2026-12-27), to be decided in the next session.** Claude's proposal: remove it, keep only the Icecat exclusion and the skip of social and review pages, and replay free from saved searches to see products without a page, right values and wrong values.
- Whether another search provider returns better links than Tavily has not been compared.

# The list of what is left
At the top of `docs/phase6b-plan.md`, "Where the phase stands".
