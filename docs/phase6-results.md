# Phase 6 results: breakdown of the final run

The fresh 45, both versions, from the saved runs (`fresh6fixed`, `fresh6agent`). No search and no model call.
Every table, plus the list of values behind section 4: `uv run python validation/report_phase6.py`.
How the phase was built, and the headline comparison: `docs/phase6-plan.md`.

## 1. Values per category

Of the values the key knows. Coverage = right / key values. Accuracy = right / filled.

| Category | Version | Key values | Filled | Right | Wrong | Rejected by our checks | Blank | Coverage | Accuracy |
|---|---|---|---|---|---|---|---|---|---|
| Monitors | Fixed | 105 | 68 | 60 | 8 | 10 | 27 | 57% | 88% |
| | Agent | 105 | 72 | 64 | 8 | 14 | 19 | 61% | 89% |
| Headphones | Fixed | 46 | 40 | 39 | 1 | 3 | 3 | 85% | 98% |
| | Agent | 46 | 38 | 38 | 0 | 3 | 5 | 83% | 100% |
| Bookcases | Fixed | 50 | 18 | 6 | 12 | 5 | 27 | 12% | 33% |
| | Agent | 50 | 15 | 6 | 9 | 3 | 32 | 12% | 40% |
| Apparel | Fixed | 50 | 35 | 34 | 1 | 1 | 14 | 68% | 97% |
| | Agent | 50 | 37 | 36 | 1 | 0 | 13 | 72% | 97% |
| Furniture | Fixed | 25 | 11 | 5 | 6 | 0 | 14 | 20% | 45% |
| | Agent | 25 | 13 | 6 | 7 | 0 | 12 | 24% | 46% |
| **All** | Fixed | 276 | 172 | 144 | 28 | 19 | 85 | 52% | 84% |
| | Agent | 276 | 175 | 150 | 25 | 20 | 81 | 54% | 86% |

- **The category decides the score, not the version.** Between categories coverage runs from 12% to 85%; between the two versions it never differs by more than 4 points.
- **The 84% and 86% accuracy are an average of two groups:** 88% to 100% in monitors, headphones and apparel, 33% to 46% in bookcases and furniture.
- **Values read from the seller's title** (18 and 17 values): 72% and 71% right. Bookcases: 5 of 10 and 4 of 9, a size in the title taken for the width ('76" bookcase' gave width 193 cm).

## 2. Confidence: how often each level is right

Right / filled.

| Category | Version | High | Medium | Low |
|---|---|---|---|---|
| Monitors | Fixed | 36/40 (90%) | 15/18 (83%) | 9/10 (90%) |
| | Agent | 29/32 (91%) | 24/25 (96%) | 11/15 (73%) |
| Headphones | Fixed | 8/8 | 28/29 (97%) | 3/3 |
| | Agent | 15/15 | 19/19 | 4/4 |
| Bookcases | Fixed | none | 5/15 (33%) | 1/3 |
| | Agent | none | 6/15 (40%) | none |
| Apparel | Fixed | 5/5 | 21/21 | 8/9 (89%) |
| | Agent | 7/7 | 22/22 | 7/8 (88%) |
| Furniture | Fixed | none | 1/1 | 4/10 (40%) |
| | Agent | none | 5/6 (83%) | 1/7 (14%) |
| **All** | Fixed | 49/53 (92%) | 70/84 (83%) | 25/35 (71%) |
| | Agent | 51/54 (94%) | 76/87 (87%) | 23/34 (68%) |

- **Overall the order holds** (high above medium above low), which it did not in Phase 5.
- **"Medium" means two different things:** 97% to 100% right in headphones and apparel, 33% to 40% in bookcases. One review rule for all categories cannot be right for both.
- **Monitors, high: 90%.** 4 and 3 wrong values carry the top level; Phase 3 measured 98.7% on the golden monitors.

## 3. Review, and the two samples

| Category | Version | To review | of those, with a wrong value | Published | of those, with a wrong value |
|---|---|---|---|---|---|
| Monitors | Fixed | 7 | 4 | 3 | 1 |
| | Agent | 10 | 5 | 0 | 0 |
| Headphones | Fixed | 3 | 0 | 7 | 1 |
| | Agent | 5 | 0 | 5 | 0 |
| Bookcases | Fixed | 6 | 3 | 4 | 2 |
| | Agent | 5 | 4 | 5 | 2 |
| Apparel | Fixed | 5 | 1 | 5 | 0 |
| | Agent | 4 | 1 | 6 | 0 |
| Furniture | Fixed | 4 | 3 | 1 | 0 |
| | Agent | 4 | 3 | 1 | 0 |
| **All** | Fixed | 25 | 11 | 20 | 4 |
| | Agent | 28 | 13 | 17 | 2 |

Each published product with a wrong value has one wrong value (4 and 2 out unseen).

| Main reason (first rule that fires) | Fixed: products / with a wrong value | Agent |
|---|---|---|
| A low value | 15 / 7 | 15 / 6 |
| Rejected fields | 3 / 2 | 3 / 3 |
| Conflict or partial field | 0 | 3 / 1 |
| Medium 20% sample | 4 / 1 (NB3, NB6, NB10, NA3) | 4 / 2 (NB6, NB10, NA3, NF5) |
| Random 10% sample | 3 / 1 (NM2, NH3, NA6) | 3 / 1 (same three) |
| Published | 20 / 4 | 17 / 2 |

- **The agent's "2 unseen against 4" is partly more review, not better values.** It sends all 10 monitors to review and publishes none; the fixed pipeline publishes 3 monitors, one with a wrong value. In headphones it reviews 5 against 3. Both versions let out the same 2 bookcase widths, read from the seller's title (NB1, NB7). The fixed pipeline's other 2: the HP OMEN's USB-C count (NM7, where the key itself is arguable) and a headphone weight of 308 g against 312 (NH10, a near miss).
- **The samples are too small to read here:** 7 products per version, 2 and 3 with a wrong value. They are built to measure an error rate on thousands of products, not to catch errors in 45.

## 4. Pages: from search result to usable page

A usable page: downloaded, about our product (matching score 0.55 or more), with at least 2 of our fields.

| Category | Version | Looked at | Skipped: site refuses us | Download failed | Downloaded | Rejected: review, list or comparison page | Rejected: not our product | Rejected: under 2 fields | Usable | Products with a usable page |
|---|---|---|---|---|---|---|---|---|---|---|
| Monitors | Fixed | 48 | 17 | 5 | 26 | 2 | 10 | 0 | 14 | 9 of 10 |
| | Agent | 48 | 0 | 5 | 43 | 5 | 9 | 0 | 29 | 10 of 10 |
| Headphones | Fixed | 68 | 29 | 11 | 28 | 3 | 10 | 1 | 14 | 10 of 10 |
| | Agent | 42 | 0 | 7 | 35 | 7 | 12 | 4 | 12 | 10 of 10 |
| Bookcases | Fixed | 191 | 125 | 19 | 47 | 10 | 31 | 2 | 4 | 3 of 10 |
| | Agent | 46 | 0 | 12 | 34 | 7 | 21 | 4 | 2 | 2 of 10 |
| Apparel | Fixed | 106 | 68 | 8 | 30 | 5 | 11 | 0 | 14 | 8 of 10 |
| | Agent | 32 | 0 | 7 | 25 | 4 | 8 | 0 | 13 | 7 of 10 |
| Furniture | Fixed | 32 | 12 | 2 | 18 | 1 | 6 | 0 | 11 | 4 of 5 |
| | Agent | 25 | 0 | 5 | 20 | 2 | 4 | 0 | 14 | 4 of 5 |
| **All** | Fixed | 445 | 251 | 45 | 149 | 21 | 68 | 3 | 57 | 34 of 45 |
| | Agent | 193 | 0 | 36 | 157 | 25 | 54 | 8 | 70 | 33 of 45 |

- The agent skips nothing because sites known to refuse us are taken out of its list first (D121): 346 results hidden, 114 of them in apparel and 91 in bookcases.
- **Failed downloads** (45 and 36): refused or bot check 17 and 16, timed out 14 and 8, certificate or address error 9 and 7, page gone 5 and 5.
- **Bookcases:** the fixed pipeline looked at 191 results; 125 sat on sites that refuse us, 47 were downloaded, 31 of those were another product, 4 were usable.
- **The agent read more usable pages (70 against 57) and got 6 more values.** Monitors: 29 usable pages against 14, 4 more values.
- **The agent rarely stops by itself:** 10 of 45 products; 33 ran into the 5-page limit, 2 ran out of steps. 69 searches of its own.

## 5. The values we did not get right, by cause

"A page states it" is a rough text search of the usable pages for the key's value: the number in cm, inches or mm, a word for a choice, a port's name (not its count), and color words that sit on most pages. Read those two columns as an upper limit.

| Category | Version | Not right | No usable page | Blank: no page read states it | Blank: a page states it, not read | Rejected by our checks, a page states it | Rejected, no page states it | Wrong value |
|---|---|---|---|---|---|---|---|---|
| Monitors | Fixed | 45 | 9 | 5 | 13 | 8 | 2 | 8 |
| | Agent | 41 | 0 | 5 | 14 | 12 | 2 | 8 |
| Headphones | Fixed | 7 | 0 | 3 | 0 | 1 | 2 | 1 |
| | Agent | 8 | 0 | 5 | 0 | 1 | 2 | 0 |
| Bookcases | Fixed | 44 | 27 | 0 | 0 | 3 | 2 | 12 |
| | Agent | 44 | 31 | 2 | 0 | 1 | 1 | 9 |
| Apparel | Fixed | 16 | 10 | 1 | 3 | 0 | 1 | 1 |
| | Agent | 14 | 13 | 0 | 0 | 0 | 0 | 1 |
| Furniture | Fixed | 20 | 5 | 8 | 1 | 0 | 0 | 6 |
| | Agent | 19 | 5 | 7 | 0 | 0 | 0 | 7 |
| **All** | Fixed | 132 | 51 | 17 | 17 | 12 | 7 | 28 |
| | Agent | 126 | 49 | 19 | 14 | 14 | 5 | 25 |

- **Two different problems.** Bookcases and apparel lose values because no page is found (27 to 31 of 44, 10 to 13 of 14 to 16). Monitors have a page for 9 and 10 products of 10 and still miss 41 to 45 values: about half are on a page we read, left blank or thrown away by our own checks (21 and 26), mostly ports, color and dimensions.
- **Furniture:** the pages we read do not state the sizes and weights the key has (7 and 8), and 6 and 7 values are wrong (the Aeron and Leap pages list several sizes).
- **Headphones** have little left to gain.

## 6. The phase against its done criteria (`phase6-plan.md`)

| Criterion | State |
|---|---|
| 1. Steps as separate tools, each tested | Done (D110); old 40 identical before and after |
| 2. Agent loop with limits, every call saved | Done (D115); runs replay for free |
| 3. Both versions on the old 40, agent tuned only there | Done: 160 against 161, a tie; 173 against 179 after D121 and D122 |
| 4. Final run on the fresh 45, full standard report | Run done. The per-category report was missing until this file |
| 5. Verdict, logged as a decision | **Open** (VR) |
| 6. Learning: toy, explain-backs, break-its, predictions, story | Toy, 3 break-its and predictions done. Open: explain-backs for D121 and D122, the story, the LangGraph toy |
| 7. Budget | 68 credits for the final run against 50 to 60 planned, approved by VR |

## 7. Open questions these numbers raise

1. Monitors: are the "on a page, not read" values (ports, color, dimensions) really there? A hand check of about 10 would say whether reading and our checks are worth more than a better search.
2. Should bookcases publish anything at medium (33% to 40% right), or does a category need its own review rule until it is measured?
3. The agent runs into the page limit on 33 of 45 products. Is it deciding when to stop, or only which page comes next?

## 8. Design review: why the agent did not beat the fixed pipeline (2026-12-26, VR asked)

From the saved final run, no credits. What the agent decides: which listed result to open, when and how to search again, when to stop. Everything else is the same code as the fixed pipeline (D102).

**How close the two runs are**
- Right in both 140 values, only the agent 10, only the fixed pipeline 4. Taking the better one value by value gives 154 of 276 (56%).
- Both chose the same best page on 22 of the 31 products where each had one. The agent's first open was result 1 of our own ranking on 34 of 45 products.
- Of the agent's 301 steps, 69 read a usable page. 122 opened a page that was no use (54 another product, 35 failed downloads, 25 a list or review page, 8 too thin). 27 were calls our code turned down (11 searches with none left, 8 the same search words again, 8 a page already opened).

**Causes, biggest first**
1. **No new ability.** Same tools, so the agent can only reorder steps the fixed pipeline already takes. What limits both is sites that refuse us, and a refusal is final (D30). On its 12 products without a page, the seller's or brand's own site refused us or failed on at least 9 (Crate & Barrel, West Elm, John Lewis, Argos, Sunspel, Safco, Ralph Lauren, Loaf, Bloomingdale's); what was left to choose from was Pinterest, Facebook, eBay and other products on Amazon. No choice fixes that. The phase start had measured it: better searches reach at most 5 of 11.
2. **Its choices cannot reach half the misses.** Of the agent's 126 values not right, 58 are reading and checking (14 on a page but not read, 19 rejected by our checks, 25 wrong). The model never reads a page or writes a value, by design, so it cannot say "this page lists three sizes, read size B" or ask for one blank field again.
3. **It chooses almost blind.** Per result it sees a title cut to 90 characters, the site's name and our label. Not the search engine's text for the result (about 900 characters, already paid for), not the address. After a failure it is told "low score" and nothing more. The list is already in our ranking's order, so the simplest move is to follow it.
4. **The fixed pipeline got the agent's advantages too.** Reading every usable page, settling pages that disagree (D111) and the check fixes (D121, D122) went into both. Fair, and the reason 7 check rules added more than the agent did.
5. **The budget punishes bad luck.** 5 pages per product, failed downloads included; the fixed pipeline gets 5 per search, up to 10. Ralph Lauren shirt (NA1): all 5 pages went on four certificate errors and one refusal. Only a refusal closes a site: ercol.com was opened 3 times for 3 list pages, amazon.com 4 times for 4 other products.
6. **A small model decides** (8B, local, no thinking). 41 of its searches named one blank fact ("Dell U2723QE color"), which mostly brings back the same sites; one product (NB5) spent 6 steps asking for searches it no longer had.
7. **45 products cannot show a small gain:** the 95% range for the coverage gap is -1.0 to +5.4 points.

**What this result does and does not say.** It says: a small model reordering the same steps, on the same pages, adds little. It does not say an agent cannot help. Agents pay off where the next step cannot be planned ahead and the tools give real options; here the path is known (search, rank, open, read) and the tools give none.

**Checked and dropped:** the search engine's short text for results on refusing sites does not hold the sizes (read by hand for 3 bookcases), so "read the snippet when the site refuses" is not a way round. A rough text search said 49 of 55; false matches on common numbers.

**Ruled out by D30:** reading a refusing site's page through the search provider.

## 9. The agent's 126 misses by cause, read by hand (2026-12-26, VR asked)

Every value the agent did not get right, checked against the saved pages and the reader's saved answers: `validation/misses_phase6.py`. No search, no model call. Sections 5 and 8 used a rough text search; this replaces their counts for the agent.

| Cause | Values | Who could fix it |
|---|---|---|
| **No usable page: the right site refuses us or fails** (Crate & Barrel, West Elm, Safco, Argos, Sunspel, Loaf; 2 more products with only refusing shops or other products) | 33 | Nobody under D30 |
| No usable page: the search found nothing that names the product (Reiss sweater) | 5 | Search |
| **No usable page, but one existed** and the agent did not reach it (3 products; the fixed pipeline found it) | 11 | Page choice. The fixed pipeline got 2 of these 11 right |
| **Reading: the value is on a page the agent read**, the reader missed it or took the wrong row or size | 18 | A reading step |
| **Our code lost a value the reader had right** (checks 6, combining pages 5, "never mentioned means no" 3) | 14 | Code, no model needed |
| No page it read states it (7 of them a monitor's color; 5 ports named without a number) | 27 | Another page, if one exists |
| The page was another version of the product (new Studio Display, stretch shirt, a second-hand ad) | 6 | Page identity |
| The answer key or a definition is arguable (USB-C direction 4, frame material 2, mixed wood 1) | 7 | Definitions (carry-over) |
| Wrong value from the seller's title (bookcases: '76" bookcase' read as width) | 5 | A title rule |
| **Total** | **126** | |

**How many of the 58 a reading step could fix: 18 at most** (the 58 were: on a page but not read 14, rejected 19, wrong 25).
- **5 are "which size is ours":** Aeron Size B width, height, depth and weight, Saarinen 42" depth. The page lists every size; the reader took another one. As far as `steps.read_values` shows, the page reader is given the brand and model number but not the seller's title, so it cannot know the size. 30 of the 45 products have no model number.
- **9 are ports:** HP 734pm (USB-A 5, DisplayPort 2, USB-C 2, Thunderbolt 2 are all on HP's page, the reader counted 1 each), Dell P2425H (2), ViewSonic, Planar and NZXT (1 each).
- **4 others:** dimensions without stand (Alienware, Dell P2425H), refresh rate (ViewSonic), wearing style (Grado, right value with a quote that is not on the page).
- All 18 right would lift the agent from 150 to 168 of 276 (54% to 61%); 8 of the 18 are wrong values today, so accuracy would rise too. This is a ceiling: whether the 4B reads them right when asked again is not tested, and 5 of the 18 come from one chair.
- **A reading step is not an agent ability by itself.** Giving the reader the title, or reading blank fields a second time, can be a fixed step too.

**The 14 our code lost, for both versions:** "80+ hours" and "100 小时" rejected as battery life; "5120-by-2880" as resolution; "five" shelves; width, depth and height written with labels (Dell U2723QE); "Black, Silver" as several colors; a full port list replaced by the brand page's shorter one (Dell U2723QE, 4 ports) and a right USB-A count outvoted by another page (Alienware); noise cancelling never mentioned on Shure, Koss and Grado pages.

**Predictions (rule 3), before the result was shown:** VR "10 to 20, think so": right. Claude "18, think so", written before reading the pages: right.

**What the split says:** 38 of the 126 are out of reach of any version (refusing sites, nothing found). 37 are ours to fix without an agent (reading 18, code 14, title 5). At most 11 were the agent's page choice. The 27 that no read page states are the open part: another page may or may not have them.

## 10. Retrieval: resellers, combining, and what our pages still hold (2026-12-26, VR asked)

VR's question: the product is sold by Amazon, Walmart and others, so why do we not get its content there? From the saved runs, no credits.

- **The big shops refuse us too.** Amazon answered 17 of the fixed pipeline's 25 Amazon pages and 21 of the agent's 24 with a "Click the button below to continue shopping" wall; 6 and 3 Amazon pages were usable. eBay, Argos, Wayfair, Home Depot, Lowe's, B&H, Bed Bath & Beyond, SSENSE and Bloomingdale's answer 403; John Lewis and Best Buy time out; Walmart fails on its certificate.
- **A fault of ours:** the Amazon wall comes with status 200, so our code files it as "not our product" and never marks Amazon as refusing. Both versions keep spending pages on it (ClosetMaid bookcase: 4 of the agent's 5 pages). So in sections 4 and 8, "not our product" (68 and 54) includes 17 and 21 Amazon walls.
- **Combining:** both versions read every usable page and combine them (D111). It rarely gets the chance: with 2 or more usable pages, 13 products (fixed) and 17 (agent) of 45; from 2 or more different sites, 9 and 12.
- **Pages we already have hold data we drop:** 46 of 78 usable pages carry a structured product block (JSON-LD, the summary a shop embeds for search engines), which sits in a script and, as far as the hand-check shows, never reaches the reader. Inside: the shop's number in 66, the maker's part number in 23, a barcode in 7, color in 15, size in 16, material in 9, width and height in 5. Not measured: how many of our missing values it would fill.

## 11. The agent's 87 rejected pages, read one by one (2026-12-26, VR asked)

The agent downloaded 157 pages; our checks kept 70 and rejected 87. Each rejected page was compared by hand with our title and with what the search result had shown (title and snippet). No credits.

**The rules that reject a page, in order** (`steps.check_page`):
1. Before the download: a result is kept only if it names the brand and at least half of the title's identifying words, or carries our model number (D90). Results on sites known to refuse us are hidden.
2. The download fails (refused, gone, timed out, certificate error). Not among the 87; these are the 36 failed downloads.
3. A short page with bot-check words (captcha, "are you a robot", "access denied").
4. A search-results page.
5. A review, blog, forum or test page: one of those words in the page's title or address (VR, 2026-12-15, after a review of another model was read). Not applied to the brand's own site.
6. A forum, a collection or category page, or a comparison page (from the address).
7. Match score under 0.55: how many of our title's words the page's name has, and how many of the page's words are ours. No brand on the page gives 0.
8. Fewer than 2 of our fields mentioned on the page.

| What the 87 were | Pages | Rejected rightly? |
|---|---|---|
| A wall or an empty page, filed as "not our product" (21 Amazon, 4 others) | 25 | A block, wrongly named; never marked, so tried again |
| Another product (another size, a drawer chest, a file cart, a generic "3-seater sofa") | 23 | Yes. For most, the title in the agent's list already said so |
| Our product, rejected by the match score | 6 | **No**: "Short-Sleeve" against "Short Sleeve" (2), a title in another language (2), a spec site's own wording, a second model number on the page |
| Review, blog or comparison page | 20 | By the rule, yes. About 13 have "review" in the result's title, so the rejection was known before the download. Some hold a clean spec table of our exact product |
| Collection or category page | 5 | At least 1 **no**: ercol's own page titled "Shalstone Shelving Unit", our product |
| Fewer than 2 of our fields | 8 | 5 are our product. One held the exact value we lack: Shure's user guide, "Weight 268 g" |

- **15 of the 87 are Pinterest, Facebook or YouTube** (Pinterest alone 10). None was usable.
- **So about 40 of the 87 downloads were predictable** from what we had before downloading (review in the title 13, social sites 15, another product named in the title about 20, with overlaps), and 25 more were walls.
- **Why the agent opened them anyway:** its rules say "while something is blank, open another result" and never say which pages our code always rejects. When the good results are gone (refusing sites are hidden), it opens the bad ones, and each costs one of its 5 pages.
- **The 90-character title and the missing snippet** were Claude's choice when building the loop (2026-12-25), not a recorded decision and never put to VR. No hard reason: 10 snippets are about 2,300 tokens and the model's window is 16,384. For telling our product from another, the title was mostly enough. Where the snippet adds something is content: Shure's snippet shows "Weight. 268 g", the one value missing there.
- **The "2 fields" rule is in English only** (word patterns), so Apple's Thai page and Shure's Chinese page fail it, and it does not look at which fields are still blank.

## 12. Are we asking for the right fields? (2026-12-26, VR asked)

VR's question: do we ask for fields a manufacturer does not publish, and is that why bookcases and furniture are low? Agent, fresh 45, per field. "With a page" leaves out products where no usable page was found.

| Category | Field | Key values | Right | Right with a page |
|---|---|---|---|---|
| Monitors | screen size, refresh rate, resolution, panel type | 40 | 36 | 36 of 40 |
| | color | 10 | 2 | 2 of 10 |
| | ports (each port type is one value) | 48 | 23 | 23 of 48 |
| | dimensions without stand | 7 | 3 | 3 of 7 |
| Headphones | wearing style, connection, battery life, weight | 36 | 31 | 31 of 36 |
| | noise cancelling | 10 | 7 | 7 of 10 |
| Bookcases | material, width, height, depth, shelves | 50 | 6 | 6 of 19 |
| Apparel | material, material percent, fit, closure, care | 50 | 36 | 36 of 37 |
| Furniture | frame material, width, height, depth, weight | 25 | 6 | 6 of 20 |

- **The fields are published.** Every value in the answer key was taken from the brand's or seller's own page (the key's source column). The key marks only 7 values as unknown: 3 monitor sizes without stand, 3 battery lives (wired headphones have none), 1 weight.
- **Apparel shows the lists are sound:** 36 of 37 right wherever a page was read. Its misses are all "no page".
- **Bookcases and furniture are low for other reasons:** no page (31 and 5 values), another version's page, and pages listing several sizes. The fields are plain ones: material, width, height, depth, shelves, weight.
- **Four fields are shaky by definition, not by availability:** monitor color (pages rarely state it: 2 of 10), noise cancelling "no" (a maker does not write what a product lacks), a chair's frame material (aluminium and plastic), and which way a USB-C port points.
- **Not changed:** the field lists and the key. Dropping a field after seeing its score would flatter the result.

