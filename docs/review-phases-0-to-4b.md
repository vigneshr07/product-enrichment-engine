# Review of Phases 0 to 4b

2026-12-15, by Claude, asked for by VR. Three passes on the same day, each from a different side. This file holds all three, so the findings are in one place. What was decided from them: `docs/decisions.md` D78 to D81.

**The question VR asked:** are the two weeks of work good, and can they become a standalone enrichment tool for catalog teams, in any category, with little manual work?

**Answer in three lines**
- The method is sound and stays: a quote for every value, checks in code, a golden set, confidence levels.
- It has only been proven on 200 monitors. The web steps cannot run on any other product today.
- Whether it is useful beyond monitors is not known. Another review can't answer that, real products can. That is Phase 5 (D79).

## The three passes
| | Pass 1 | Pass 2 | Pass 3 |
|---|---|---|---|
| **Side** | Engineer: is it built and measured well? | Skeptic: does it hold on products it has never seen? | Customer and operator: does it save work, and can someone run it? |
| **Main finding** | The web steps are tied to the golden set | Outside monitors it can accept the wrong product's page | It saves little work today, but a simpler setup looks possible |

**How they were done:** reading the code, docs and saved results; running the unit tests; recomputing scores from saved runs; made-up products and small local model runs in a scratch copy. No web calls. Error analysis on dev. Pass 3 took about 10 minutes.

## What is good and stays
1. Every value has a quote that code finds in the source. Blank is better than wrong.
2. Golden set, predictions before runs, and replay of saved answers in seconds.
3. Finding that missing pages, not the model, limited coverage. Phase 4b took test coverage from 41.4% to 61.9% (with brand).
4. Field definitions live in a settings file per category.
5. Blocks are respected. Decisions and mistakes are written down.

## Findings

### Tied to the golden set
- **F1.** Page search, page checks and the page tier only read the 200 golden products. The page check also loads the answer key.
- **F2.** Four separate commands. Common Excel exports and other column names crash the first one. One category per run.
- **F3.** Rules were written after reading test mistakes since Phase 2 (D39, and page rules in 4b), so test is no longer a clean test.

### Wrong product risk
- **F4.** A page is matched on a code in the title. "Samsung Galaxy S24 128GB" is searched as `128GB`, and a Galaxy A15 128GB page passed every check. Of 12 made-up titles from other categories, 5 gave a good code, 4 a misleading one, 3 none.
- **F5.** Barcodes are never used (123 of 200 products have one). They would help less than hoped: only 17 of the 81 dev pages in use show the product's barcode.
- **F6.** The local model as a "same product?" check accepted 0 of 33 wrong products, but doubted most right ones: of 80 dev pages in use it called 23 the same, 33 unsure, 24 different. Good as an extra yes, not as the only gate.
- **F7.** Other page checks assume electronics: at least 5 measurements on the page, and any shop page with "review" or "test" in its title is refused.

### Little work saved
- **F8.** On test, 373 of 700 blanks get filled, but only 71 reach the catalog without a person opening the product (dev: 391 and 123). 79 of 100 test products go to review. Measured before the D78 fixes.
- **F9.** Checking values instead of whole products: on dev, 34 to 59 checks instead of 268, with 97.7% to 99.4% of the unseen values right. Chosen on dev, so still to be confirmed.
- **F10.** The output has 78 columns, no product name, no link to the page, and ignores values the team already has.

### A simpler setup looks possible
- **F11.** With the monitor rules removed, dev accuracy falls from 97.0% to 87.7%. Almost all of the loss is color (65%) and dimensions (63%); the other five fields stay at 94% or more.
- **F12.** With only a plain field list, no patterns and no rules: 87.9%. The prompt wording was still the tuned monitor one, so a new category may do worse.
- **F13.** If a person checks the first 20 to 30 products and only the proven fields publish on their own, about 62% of filled values go out at about 98% right (simulated on dev).
- **F14.** Three made-up categories (t-shirts, vitamins, bookcases), 2 products each, clean text: 20 of 24 values right, 3 missed, 1 wrong.

### Running it day to day
- **F15.** When search credits run out, the saved search results of that product are deleted and the program still ends normally. A run stopped half way loses the searches already paid for.
- **F16.** Pages are stored by product ID alone, so two files using the same IDs would mix. No fetch date is kept.
- **F17.** Time: about 25 s of model time per product, plus downloads. 1,000 products take about 13 to 15 hours one at a time.
- **F18.** Impossible values pass if the quote is real (999 Hz). Text starting with "=" reaches the output file as is, which a spreadsheet may run as a formula. 5 encrypted PDFs could not be opened.
- **F19.** No start command, no licence file, no check of robots.txt, no check of site and data terms for use outside learning.
- **F20.** The golden answers, saved pages and runs (about 690 MB) are not in git, and Time Machine has no disk set up on this Mac.

### Already fixed (D78)
Confidence cap for shop pages, brand marked down by mistake, lost rejection reasons, scores without brand, outdated docs.

## Where the passes were wrong
| Said | Correct |
|---|---|
| Pass 1: the checks threw away 47 right port counts | In 42 of them the page did not state the count; the model guessed. The checks did their job (also tested in D26). |
| Pass 1: up to 22 right dimensions lost on dev | 13 rejected quotes really say "without stand" |
| Pass 1: 1,000 products take 7 hours. Pass 2: 11 hours | About 13 to 15 hours, with downloads at the measured pace |
| Pass 2: most wrong values from a wrong page would be published unseen | Not shown. On monitors, 32 of 33 products using a shop page went to a person |
| Pass 2: the barcode is the strongest proof and should come first | Only 17 of 81 pages show it |
| The general tool was a new request | It was already in the Phase 1 design (content teams, not technical) and in D49 (2026-12-09) |

## Why it was not caught earlier
Starting with monitors only was an open choice (D49). Tying the web steps to the golden files was not: Claude built them that way in Phase 4b and never listed it as an assumption. Every check then ran on the same 200 products, so nothing failed. It is now assumption #42.
