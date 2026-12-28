# Phase 7 results: the route to the goal (2026-12-27 to 2026-12-29)

Plan, signed test sections, guesses and every detail: `docs/phase7-plan.md`. Decisions: D139 to D169.

## What we reached
On 40 products that the tool, Claude and VR had never looked at (8 in each of 5 categories, 219 graded values, the tool as shipped):

| | Coverage | Accuracy |
|---|---|---|
| Before: our rule alone | 64% (141 of 219) | 88% (141 of 160) |
| **Everything the tool writes** | **67%** (147 of 219) | **94.8%** (147 of 155; 95% rounded) |
| **Of that, out with no person** | **35%** (76 of 219) | **96%** (76 of 79) |

- **Accuracy: at the goal, short by one value** (goal 95%). It was 88%.
- **What goes out with no person keeps the 95% promise:** confirmed on new products, by the rule fixed before the run. It has no room: one more wrong value makes it 94.9%.
- **Coverage: not at the goal** (goal 90 to 95%). It moved 3 points.
- 15 of 40 products have every key value right; 8 more are one value short.

| Category | Coverage | Accuracy |
|---|---|---|
| Monitors | 93% | 97% |
| Headphones | 89% | 92% |
| Apparel | 67% | 92% |
| Furniture | 31% | 92% |
| Bookcases | 26% | 100% |

With the search provider's saved page copies (test only, D144): 73% and 97%; out 40% and 99% (88 of 89).

## Why coverage is 67% and not higher
**The big reason: for 11 of the 40 products the tool never got a usable page.** That alone is 47 of the 72 missing values, 21 of the 33 missing points. On the other 29 products coverage is 85%. The tool cannot fill what it cannot read; reading and judging are not where most of the loss is. Bookcases and furniture carry 52 of the 72.

| Reason | Values | Points | Can we fix it? |
|---|---|---|---|
| **The site refuses our download** (6 products: store brands and marketplaces such as Pottery Barn Kids, AllModern, Zara, Amazon) | 27 | 12.3 | **No, accepted as the limit** (D30, D123, D167) |
| The search did not return the product's page (3 products) | 11 | 5.0 | Perhaps; likely little, as those sites refuse us too |
| The pages we read do not state the value | 10 | 4.6 | Only with more pages; blank is the right answer |
| The tool wrote a wrong value | 8 | 3.7 | Partly |
| The page's text sits inside scripts (1 product) | 5 | 2.3 | Yes: tried on one product, 4 of 5 values right |
| Our name check read the site's menu as the product name (1 product) | 4 | 1.8 | Yes |
| The only page that passed was another product (1 product) | 4 | 1.8 | Partly |
| Single cases: the judge refused, a port type not read, our own check | 3 | 1.4 | Not worth a fix each |
| **Total** | **72** | **33** | |

## What would raise it
1. **Our own page reading (about 4 points at most):** read text inside scripts when the visible text has none of our fields; stop the name check reading menus. Free.
2. **Downloads that fail on a certificate check (not sized):** 33 in this run, on brand sites that do not refuse us. One of them states the right weight for the sofa whose wrong weight went out.
3. **A better search (5 points at most, likely less).**
4. **Another source for products behind refusing sites (about 12 points):** a supplier's bulk feed, or saved copies once their terms are checked. Outside what the tool does alone.

Items 1 and 3 together reach about 76% at most. **So 90 to 95% for all categories is out of reach by reading the open web alone.** The tool fits categories whose makers publish their specs openly. All of this is on the backlog in `docs/phase8-plan.md`; none of it is approved to build.

## What we did
| Step | Result |
|---|---|
| Count agreement between sites in code | The base of the release rule; matches the earlier hand count on 85 products |
| One paid model call per product judges the pages (Claude Sonnet 5.6); code checks every claim | 7.16 dollars in all, of 18 allowed |
| A release rule in code: out, to a person, or blank | Out needs 3 agreeing site families, or the brand's own page for the exact product |
| One command from a product file to a filled file, a review list and a report | `validation/run_set.py` |
| Run C, 8 development products | 0 wrong values out |
| Run D, 40 studied products, with copies | From 75% and 87% to 81% and 96%; out 45% and 99% (89 of 90) |
| Cold review of the code | 17 defects, the 10 that mattered fixed before the final test |
| Run E, 40 never-seen products | The result above |
| Independent review of run E's grading | Every count reproduces; "95%" corrected to 94.8% |

## Confidence against accuracy (run E, as shipped)
| | Right |
|---|---|
| Level high, before the judge | 33 of 35, 94% |
| Level medium | 61 of 68, 90% |
| Level low | 47 of 57, 82% |
| Final: out with no person | 76 of 79, 96% |
| Final: sent to a person | 71 of 76, 93% |

The order holds, but "high" alone would not keep the promise; the release rule does. Review is costly for what it finds: 5 wrong values in 76.

## Guesses against the result (run E, as shipped)
| | Everything written | Out with no person |
|---|---|---|
| VR (think so) | 75 to 80%, 93 to 98%: coverage too high, accuracy right | 35 to 45%, 95% or better: right |
| Claude | 60 to 70%, 93 to 96%: right | 28 to 38%, 95% or better: right |

## Limits
- **40 products, 79 values out.** With 3 wrong, the true error rate could be as high as about 10%. 60 of the 79 are monitors and headphones.
- **The key** is a model's draft that VR completed; it holds what one page a product states, so a value found elsewhere earns no credit. Two products have no page noted.
- **Two changes after the code freeze,** both declared: a crash fix, and a loader fix that redid one monitor. Without the second: 94.2% written, 96% out.
- **Speed:** 2 h 11 min for 40 products.
- Run D's key was not checked by a person beyond 22 of its 91 review rows.

## The two reviews at the close (2026-12-29)
- **The grading:** every count reproduces; "95%" corrected to 94.8%.
- **The code changed after the first cold review:** 32 findings, all confirmed by a second reader. Five could let a wrong value out in a future run; none occurs in a value this test sent out, so the result stands. Ten are fixes whose test would not notice the fix being removed. Not fixed yet: first in `docs/phase8-plan.md`, before any new run.

## State
**Closed 2026-12-29 (VR),** without the 2-minute story, which VR moved to the next session.
