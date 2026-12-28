# Phase 7 plan: the route to the goal

**Results in short: `docs/phase7-results.md`.** Decisions: D139 to D169. Background, the month's review and the evidence: `docs/review-and-route-2026-12-27.md`.

## Where the phase stands (kept current; the one list)
Goal: coverage 90 to 95%, accuracy at least 95%, all categories together; a direction, not a pass mark. **Today (run E, 40 never-seen products, VR's completed key, the tool as shipped):** everything the tool writes 67% coverage and 94.8% accuracy (147 of 155); out with no person 35% and 96% (76 of 79): confirmed on new products. On studied products with copies (run D): 81% and 96%; out 45% and 99%. Before Phase 7: 75% and 87% on the clean 40. **Where the limit sits:** about 12 of the 33 points to full coverage are behind sites that refuse us, accepted as the limit (D167); the search and our own page reading add at most about 9 more, so about 76% (an earlier "about 80%" had no derivation). Monitors are at the goal (93%, 97%), headphones close (89%, 92%); furniture (31%) and bookcases (26%) are not. **Phase closed 2026-12-29.** Item 7 went to the backlog (VR).

**The big items, in order**

| # | Item | What it is for | State |
|---|---|---|---|
| 1 | Count agreement between sites in code; replay on the 85 earlier products (free) | The base of the release rule | **Done 2026-12-27.** `enrichment/agreement.py`, 16 tests, `validation/agreement_replay.py`. The replay gives the earlier count exactly: trusted 149 of 150, sampled 51 of 55, to a person 117 of 144 (349 values) |
| 2 | The hosted judge on ONE product (the Aeron), then a second product of the main wrong-value kind. Judge: the mid model for all products (D153) | Does the paid judge help at all, and what does a product cost | **First product done 2026-12-27 (run B, signed):** 0.10 dollars, 16 seconds, 9 pages. 4 of 5 right and 1 near miss, against 2 of 5 before; all five quotes and proofs found by code. The go rule (at least 3 of 5 right with a findable quote, cost fits) is met. The near miss: the page gives depth as a range (27.5 to 28.3 inches), our converter takes the first number, the key the last. **Second product done 2026-12-27** (a bookcase whose only 2 pages are second-hand listings of other furniture; 0.03 dollars): the judge answered "cannot tell" on all 5 fields and named why (the sizes belong to a TV unit and a sideboard). Before: 4 wrong values. After: 0 wrong, 0 right. Spent in all: 0.13 dollars. VR's go for item 3: 2026-12-28 |
| 3 | The rest of the build: the judge's claims into our checks, the release rule, review per value, one command, the three-row report with the product count | The tool | **Built 2026-12-28, not yet used with new paid calls.** `enrichment/release.py` (the rule, 15 tests), `validation/phase7.py` (`run`, `seed`, `report`; 9 tests). Checked free on the 85 earlier products with the two saved judge answers: 150 values go out by the 3-site rule, the same 150 as item 1; 120 of 120 right where graded (the 10 old monitors use another scorer). Judge answers are saved by request, so a rerun pays nothing. The run never reads the answer key; only `report` does. **Decided and built 2026-12-28 (D154):** a size range is its top value; the Aeron's saved answer now checks out 5 of 5 right. A saved judge answer belongs to its exact request: the change altered one reader line of the Aeron's request, so that answer no longer applies and item 4 pays for it again (about 10 cents). D155 (VR): a value only the seller's title states goes to a person. **Not built:** search and download inside this command (it starts from a run of `validation/round_b.py`); grading of the 10 old monitors |
| 4 | Development run on 8 of the 85 earlier products, one break on purpose, then the freeze (a local commit) | Proof it runs end to end before the scored run | **Run C done 2026-12-28 (signed), passed.** 8 products (NF1, NF2, NB9, NB4, NA10, NM5, NH3, T1), 7 paid calls, 0.38 dollars (about 5 cents a product); spent in all 0.51 of 18. **Wrong values out with no person: 0** (11 out, 11 right; the pass rule allows 1). Everything written: 27 right and 8 wrong (77%), from 26 right and 17 wrong (60%) before. The judge made 4 wrong values right, blanked 5 wrong ones, and blanked 3 right ones on one monitor whose only page is the 4K sister model (correct by the rule: not our exact product). 7 wrong values stay, all on the review list, each from one shop or one second-hand listing. The headphones that should not change did not, and 3 more of its values went out by the brand-page rule. **The break on purpose:** the first 4 run again in paid mode paid nothing and wrote identical files. No score to quote: these products shaped the rules. **Loading the clean 40 works (2026-12-28, no key, no judge, nothing graded):** all 277 saved pages of the run `pages20C` load (207 our own, 70 copies). Offline estimate for run D: 35 judge calls, likely about 2.20 dollars, at most about 7. **The 72 held copies the saved run skipped were read by the local model** (free, no failures): 349 pages now, 142 copies. **Frozen at `cce2f52`.** Next: VR's yes for run D |
| 5 | The scored run, once, on the clean 40 | The result | **Run D done 2026-12-28, once, on the frozen commit `cce2f52`.** 34 judge calls, none failed, 2.47 dollars (spent in all 2.98 of 18). Result below ("Run D: the result"). Reached on studied products, not yet confirmed |
| 6 | VR works the review list and checks the key (D148) | Row 3, and a key a person has checked | **Closed 2026-12-28 at 22 of 91 review rows (D165; VR: "that's okay").** So run D's row 3 stays an estimate counted from the key, and run D's key was not checked by a person beyond those rows (on 2 of the 22 the key was wrong). The key a person has checked is run E's: VR completed all 216 cells. Findings from the 22 rows are below |
| 7 | Stage 3: the hosted model steers our own search (D143). ONE product first | Fields still open | **Not done yet** (about 77 search credits left this month). What run E says about its size: on 3 of the 11 products with no usable page the search did not return the product's page, about 6 points of coverage at best. **Backlog (VR, 2026-12-28, at the re-read of the parked list): not in this phase.** First put on the list for now, then moved: code and model would build the query from the same title, brand and category, so the model adds judgment about which words matter, not new information; and the 3 products whose page the search missed sit on sites that refuse us anyway. If taken up later: ONE product first |
| 8 | The test on never-seen products with a hand-checked key (D149) | Confirms the result | **Done 2026-12-28 (run E), graded on VR's completed key: confirmed on new products.** As shipped 67% coverage and 94.8% accuracy written; out with no person 35% and 96% (76 of 79). With copies 73%, 97%; 40%, 99%. Details in "Run E: the final result" |
| 9 | Close the phase: the result, the story, the phase-end gate (D151) | | **Closed 2026-12-29 (VR).** Without the 2-minute story, moved to the next session by VR. Results: `docs/phase7-results.md`. Both reviews done; the code review's defects open Phase 8 |

**Run D: the result (clean 40, 199 key values, the key as it is; no person has checked the key yet)**

| Row | Coverage | Accuracy | VR's guess | Claude's estimate |
|---|---|---|---|---|
| Before: our rule alone, the saved run | 75% (150) | 87% (150 of 173) | | |
| 1. Everything the tool writes | 81% (161) | 96% (161 of 168) | 70 to 79%, 85 to 88% | 83%, 94% |
| 2. Out with no person (the promise: 95%) | 45% (89) | 99% (89 of 90) | 30 to 38%, above 95% | 35 to 55%, 95% or more |
| 3. After review, at best, counted from the key (not a result) | 85% (169) | 99% | 85 to 90%, 90 to 92% | 86%, 97% |

Products with every key value right: 22 of 40 on everything written (9 one value short, 9 not ready); 9 of 40 on what goes out with no person. Per category, everything written: monitors 86% and 96%, apparel 84% and 97%, headphones 82% and 100%, furniture 75% and 91%, bookcases 67% and 95%. Report: `data/validation/run_d_report_2026-12-28.txt` (local).

What the judge and the rule moved: 10 wrong made right, 5 blanks filled right, 7 wrong blanked, 3 right blanked, 1 right made wrong, 6 wrong stay wrong.

**The 38 values not right, by the step that lost them (the new list, largest first)**

| Values | Step that lost it |
|---|---|
| 9 | The judge gave a value with a quote, our own check turned it away (words for numbers, a size with no unit beside it, another language, "without stand" not seen). By eye about 7 of the 9 were right. **Fixed in general on 2026-12-28 (D156):** such a value now goes to a person. Not rerun on the clean 40; the gain must show on never-seen products |
| 9 | The product has no usable page (3 products) |
| 8 | The judge could not tell, and no page we read gives the right value |
| 6 | Port counts: 3 wrong on the review list, 3 port types not read |
| 3 | The judge believed a wrong value; all 3 on the review list |
| 2 | The judge refused, though a page gives the right value (pages about the newer version of the product) |
| 1 | Wrong and out with no person: a closure that 4 shops call "buttons", the key says zip |

The review list for VR (item 6): 91 values (70 with a value to confirm, 21 blank with candidates). An earlier "97" was a miscount: lines of the file, not values.

**Run D, three corrections after the cold review (2026-12-28).** The result stands as reported, on commit `cce2f52`; its files are kept in `data/validation/run_d_2026-12-28_cce2f52/`.
- 98 values went out with no person; 90 could be graded (89 right). For 8 the key has no value. The report now prints that count.
- One of the "3 the judge believed a wrong value" was our own converter: the judge said a sofa is 37 in high, our code stored the 87 in width from the same line.
- One value went out through a gap: the brand's page had been read as 324 by our reader and 330 by the judge, and the recount dropped the 324.

**The cold review (one fresh reviewer, told to break it; 2026-12-28).** Found no miscount in run D's 89 of 90. Found 17 defects, 10 that matter; all fixed before any freeze (D162), each with a test (523 tests): the converter overriding the judge's value; two ways round "the brand's site is not against"; a proof that proves nothing, and our own exact-product check not used; the size-range rule reading "71.9 cm - 28.3 in" as a range; a quote matching inside a longer number; the one command reading `--max-credits=80` as 0 and then writing products down as empty; a report of two tags counting every value twice; products missing from a run vanishing from the report; ungradable out values not counted; unread values (D156) with numbers the quote does not state. Left as they are: site families such as `a.ne.jp` and `b.ne.jp` counted as one, two domains of one company counted as two (assumption #62).

**VR's idea, read all 20 results (the title filter), tried 2026-12-28.** On the 10 earlier products with no usable page: 197 more results opened (403 against 206), 116 downloads, **0 pages that pass**. What the filter drops is turned away after the download anyway (not our product), sits on sites that refuse us (the largest group), or is empty. A product that should not change did not. So the filter is not why these products have no page; access is. **Decided by VR (D163): the filter stays, the switch is removed.** Not tested: products that already have pages (one tried).

**The one command, tried live (2026-12-28):** one development product (a helper-picked bookcase), 1 search credit, 72 seconds, 4 cents: 20 results, 5 downloads, 3 pages, 4 values out and 1 to a person. Run again: nothing searched, nothing paid. With copies: runs, but this product had no copy, so that path is not proven by it.

**VR's review of run D, closed at 22 of 91 rows (D164) (2026-12-28, `review/review_run_d/`).** Verdicts: 9 right, 7 wrong, 5 cannot tell, 1 filled (that one holds port text in a dimensions row, so it is not counted). VR wrote the page's own words in the "right value" column.
- **The main finding is about what a value should be, not about reading.** On 5 rows VR asks for the exact words of the page, the full composition, the range as written, or the unrounded figure ("Full exact words to be displayed", "This cannot be a single text", "We cannot just give numbers here", "Can we not give same as the range?", "Why is it rounded?"). On 3 of VR's 7 "wrong" rows the tool's value is right by the field's definition (and by the key) and too thin for VR: main material `mdf` for "laminated MDF, particleboard and tempered glass"; care `machine wash` for five lines of care text; `95` for "95% recycled nylon, 5% elastane". The tool already holds the page's words for every value (the quote). Open decision for VR: write those words out next to each value.
- **Real misses VR found, general ones:** a weight of "27 kg 200 g" stored as 27.0 (the converter drops the second unit); a battery life of 10 taken from "charge 10 minutes for 10 hours" where the playtime is 9.5; a closure `zip` for a partial zipper; port types not read (DisplayPort, the upstream USB, audio); no port type for a network socket (RJ45); no fit choice for "skinny".
- **The key is wrong or thin in places:** a chair depth where the page and the tool say 39 cm and the key 50 (the tool was marked wrong); a monitor whose page gives DisplayPort 1 and DVI 1 where the key says DisplayPort 2 and VGA 1; a key port list that lacks the upstream USB. And of 5 written values the key could not grade, VR calls 3 wrong: values with no key are not safer than the rest.
- Port counts: 3 of VR's 5 "cannot tell" are port rows. They are hard for a person too.

**PARKED by VR the same day (D165), not built: which fields are single values and which are descriptive (D164).** In its place, after run E: VR's all-specifications idea, on one product first. Kept here for the record. VR: single values are fine where the page gives one word or one number; material, care and the fabric shares should be what the page gives; a size given as a range stays a range; a weight must be exact. The split VR accepted:

| Kind | What the tool writes | Fields |
|---|---|---|
| Single value (as today) | One short value | monitors: screen size, refresh rate, resolution, colour, panel type, dimensions; headphones: wearing style, connection, noise cancelling, weight; bookcases: shelves; apparel: fit; furniture: weight |
| Value plus the page's words | The short value (needed to count agreement between sites and for filters) and, beside it, the full statement from the page | bookcases: material; furniture: frame material; apparel: care, closure; headphones: battery life |
| As the page gives it | The full list, or the range | apparel: every fabric with its share ("95% nylon, 5% elastane") in place of one number; widths, heights and depths: a range when the page gives a range (this would replace D154), one number otherwise |
| A list (as today) | Each type with its count | monitors: ports, plus a network socket type |

**Checked before building (VR's question, 2026-12-28; the 85 earlier products, saved pages only, free):**
- **The page's full words cannot be cut out by code.** Our saved page text has no line breaks: the "line" that holds a quote is thousands of characters long. And the reader's quotes are the shortest phrase that proves the value (median 23 to 57 characters: "Machine Wash", "Button"). On one jacket the reader quoted "Machine Wash" from one page and "Machine Wash Do Not Bleach Tumble Dry Do Not Iron" from another. So the full statement has to be asked from the reader and the judge (a prompt change), not found afterwards.
- **Fabric shares:** of 97 pages with a fabric value, the quote gives shares that add up to 100 on 46; on 42 it names fabrics with no share ("Cotton, nylon, elastane"); on 9 the shares are partial. So the field must also accept fabrics without shares.
- **Ranges:** 11 of 222 size values come from a range, all on furniture (adjustable chairs). About 1 size in 20.
- **Two units in one weight ("27 kg 200 g"):** 0 of 78 weight values. Rare; a small fix.

What it changes: the output file, the key's forms and the grading (a descriptive text cannot be graded by a rule, so the short value is graded and a person judges the words), the judge's and the reader's quotes for descriptive fields (the full statement, not a short one), and run E's key. Also to fix whatever is decided: "27 kg 200 g" read as 27.0; a "skinny" fit.

**Parked or not tried (re-read at the phase end; D151)**

**Moved to Phase 8 on 2026-12-28 (VR: "move everything to phase 8").** The live list is now at the top of `docs/phase8-plan.md`; this table stays as the record.

| Idea | From | Why parked |
|---|---|---|
| Remove the title filter, so all 20 search results are read ("all 20 pages") | VR | **Tried and closed 2026-12-28 (D163):** 0 pages gained on the 10 no-page products of the 85; the filter stays |
| Marks for mandatory fields per category | VR (the old tool worked this way) | After the first result (D141) |
| **All specifications of the chosen page as a second layer** (name and value in the page's words; "key specs per category plus open columns") | VR, Phase 6b; raised again 2026-12-28 | **Next after run E (D165): ONE product first.** Limits to test: one page, so no agreement count; names differ between sites; a model must lift the pairs, since our page text has no line breaks |
| **Speed: why 40 products took 2 h 11 min, and what would make it faster** (VR, 2026-12-28: "note this down, let's discuss after everything") | VR, run E's time breakdown | **To discuss with VR after run E is graded.** Measured on run E: the local model reading pages 69 min (424 readings, one page at a time, typically 9 s, slowest 42 s); downloads and page checks about 50 min (443 tries, 6 to 7 s each, sites slow or refusing); the paid judge 7 min (52 calls); searches, the rest and two stops about 5 min. About 2.4 min a product as shipped; monitors and headphones slowest (most pages). Options: (1) download several pages at once: could cut most of the 50 min, a code change, no money, the biggest cheap win; (2) a hosted model as the reader: seconds a page and many at once, costs money per page, to be priced; (3) read fewer pages a product, for example stop once three sites agree: faster, may lose values, needs a test. At today's speed 100,000 products would take months on one Mac, so it matters for Phase 8 |
| **Send fewer right values to a person** | Claude, from the confidence table, 2026-12-28 | Not tried; no searches or money needed. It does not raise coverage, it raises the share that needs no person. Of the values sent to a person, those the pipeline had marked medium or high were right 30 of 30 on run E and 33 of 34 on run D (corrected; "38 of 39" had counted 5 values with no level); the wrong ones are almost all marked low. If those went out: run E 106 of 109 out (97%), 48% of values in place of 35%. Seen on two used-up sets, so a rule built on it needs products not yet used (37 of VR's list, the helpers' 40) |
| **Let the hosted model write the first search, not only a second one** | VR, 2026-12-28 | **Backlog (VR, 2026-12-28), with item 7.** Not tried. Same experiment as item 7, placed first: the model writes the query, our code runs it (the provider's own paid search stays out, D143). Against doing it for every product: a paid call each, and it changes the search for the 29 products where today's search works. And the size is smaller than the 6 points first said: the 3 products whose page the search missed sit on sites that refuse us anyway (Amazon, the makers' own sites answering 429), so finding the page would likely not have given a usable one |
| **Read the text a page carries inside its scripts, when its visible text has none of our fields** | Claude, from the trace of run E; tried 2026-12-28 on ONE product, then counted on every page | **Works, small, not built.** One product (a sofa, 0 pages today): its 19 maker pages pass and the local reader gets 4 of 5 values right; the fifth, a weight with no unit, is rightly left out. All 357 pages run E downloaded: 30 of 33 "not useful" pages pass, none is lost; up to 9 blank key values could be filled (3 products), about 4 points of coverage at best. On the clean 40: 3 of 7 such pages pass, no product gains its first page. **Only as a fallback:** added on top of pages that already read, it gained 13 right values and lost 8, with 4 more wrong (script data also holds other variants). Found on used-up test products, so a build must be checked on others. The trial code is not in the repo |
| **Finer, category-specific value lists** ("metal" hides aluminum, iron and stainless steel; "wood" is general; furniture has three words and bookcases five) | VR, 2026-12-28, while completing run E's key | **Backlog (VR, 2026-12-28, at the re-read of this list): not in this phase.** Claude's flag: set per category it is category-specific work; the general form is one rule for which kind of field gets a pick list and which gets free text. Earlier: not changed for run E, which was frozen with today's lists. Cost to weigh: finer values mean more ways to be wrong, so a retest |
| The field-by-field split (D164): page's words for five fields, every fabric with its share, ranges kept | VR's review, Claude's table | Parked by D165: narrow, does not scale to 20 fields. The check before building is recorded above |
| "27 kg 200 g" read as 27.0; a "skinny" fit; a network port type | VR's review | Parked with D164: single cases; the weight one is a plain converter error, rare (0 of 78 weights on the 85) |
| Compare other providers (Gemini, OpenAI) as the judge, price and terms | VR | Not chosen at D142; open if the first product disappoints or costs too much |
| A written answer on the terms for saved page copies | Claude | Needed before copies are on in the tool (D144) |
| A second source for missing values: a supplier or brand feed | Review | The real way past the page ceiling; outside this phase |
| Erase the answer keys from the public history; an Icecat licence notice | Claude | VR chose the easy-to-undo option (D150); check how much of the key is Icecat data first |
| Values lost in reading or in our checks though a page states them (6b item 5; 10 on the clean 40) | 6b | The hosted judge sees the full page text and may recover some; size what is left after item 5 |
| Another search provider for products where the search returned no right page (6b item 4) | 6b | Not tried; stage 3 (a second search in other words) comes first |
| Owed from 6b: the 2-minute story, the explain-backs, spec counts for five products, parking the project-detail quiz items | Claude, VR | Moved here at the close of 6b |

**Done**

| Item | Result |
|---|---|
| The review of the month and the route | 2026-12-27, `docs/review-and-route-2026-12-27.md` |
| The decisions (D139 to D151) | 2026-12-27 |
| Answer keys out of the public repo's current version | 2026-12-27, pushed `404f7c3` |

## Before the phase (gate 1)

**Assumptions it leans on:** #62 (agreeing sites are separate opinions), #63 (a strong hosted model judges "our exact product" better), #64 (the page ceiling is about right), #60 and #6 (the keys are right enough; no person has checked them), #61 (a copy is text the provider already held).

**What limits the numbers today:** pages. Of 60 values not right on the clean 40: 23 on products with no usable page, 21 wrong, 10 lost though a page states them, 6 on no page we read.

**The ceiling (D151):** if every page we read were read and judged perfectly, about 83% coverage on the clean 40; about 90 to 91.5% with saved copies, and that leans high. So this phase cannot reach 90% coverage from the tool alone. It can reach 95% accuracy on what goes out with no person, and a higher total after review.

**Open carry-overs that touch this phase:** the two wrong-variant cases in `docs/status.md` (weight with or without the cable; a size-less value passing as the asked size) are exactly the judge's job.

## How one product flows
1. In: a product file and a field list. Out: a filled file, a review list, a run report.
2. Find and read, as today: one search, our own download, the provider's saved copy where a site refuses us (test only), the local model reads each page into a value plus a quote, code checks the quote.
3. Count agreement in code. Three or more sites, and the brand's own site not against: settled, no paid call.
4. Everything else is open. A product with open fields gets one call to the hosted model, with every candidate value, its site and quote, and the text of every page we hold.
5. The model says, per open field: the value the evidence supports, the page, the exact quote, and why the page is this exact product. Or that it cannot tell. Never from memory.
6. Code checks every claim: the quote must be found in text we hold. One site against another and the model cannot tell: blank, both values on the review list.
7. Release rule, in code (D139). Everything else with a checked quote goes on the review list, value by value. For this test, two-site values and port counts go to review.
8. Stage 3, only if its one-product try shows a gain: the model may ask for a search through our own search tool (D143). A value seen only in a search summary is a lead, never evidence. GitHub and Icecat hosts are dropped from any such search.

## What this test can show (gate 2: signed by VR before any scored run)

| Run | What it can show | What it cannot show | What we do with the result |
|---|---|---|---|
| A. Agreement count in code, replayed on the 85 earlier products. Free: no model, no credits | That the code gives the same count as the earlier hand count: about 149 of 150 right in the 3-site tier, within 1 or 2 | That the rule holds on new products; the rule was shaped on these 85 | Matches: go on. Does not match: find the difference before anything else |
| B. The hosted judge on one product (the Aeron), mid and small model; then one more product | Whether the judge returns right values with a quote our code can find; the cost of a product | That it helps in general: two products | Go if at least 3 of 5 values are right with a findable quote and the cost fits 20 dollars for the plan. If not: stage 1 only, no more spending |
| C. Development run on 8 of the 85 earlier products (never the clean 40) | That the command runs end to end; that at most 1 wrong value goes out with no person | A score to quote: these products shaped the rules | Fix what breaks, then freeze in a local commit |
| D. The scored run, once, on the clean 40, with saved copies | The three rows and the product count on the key as it is, then on the key after VR's check | Whether it holds on products we have not studied; which model is better; anything outside the five categories | Reported as it comes. Not rerun and not tuned on, whatever the result. At best: "reached on studied products, not yet confirmed" until run 8 |

**The most it can move (the ceiling for run D):** coverage of everything written cannot pass about 90%. **Claude's estimate:** everything the tool writes about 83% coverage and 94% accuracy (range 78 to 88% coverage); out with no person 95% accuracy or more, at 35 to 55% coverage; after review about 86% and 97%. Estimates, not measurements.

**What makes the result weaker than it looks:** the clean 40 have been looked at many times; the key was made by a model and no person has checked it; the key was public on GitHub until 2026-12-27 (stages 1 and 2 give the judge no web access, so it cannot reach it; stage 3 drops those hosts); copies are test-only.

**Before run D:** the code is frozen in a local commit, and that commit is written here: `cce2f52` (2026-12-28). Run D reads the saved run `pages20C` of the clean 40 plus every held copy that passes our checks (D146): 349 pages, 142 of them copies. Our own rule's pick is the saved run's; the extra copies count for agreement and go to the judge. Since the signature: D153 (the mid model only), D154 (a size range is its top value), D155 (a value only the seller's title states goes to a person). Offline estimate: 34 judge calls, likely about 2.40 dollars, at most about 7.20.

**VR's guess and signature** (typed by VR in the chat on 2026-12-27, copied word for word):
- everything the tool writes - Coverage - 70 - 79% Accuracy - 85-88%
- what goes out with no person - Coverage 30-38% Accuracy above 95%
- the result after your review - Coverage 85 - 90%  Accuracy - 90% - 92%
- How sure: think so
- Signed by VR on: 2026-12-27 (the typed guess is the signature)

## Run E: the test on never-seen products (D149, D157 to D160). Gate 2: signed by VR 2026-12-28, run and graded

**How the 40 are drawn from VR's list (written down 2026-12-28, before the list exists):** VR gives about 20 products a category. The 8 a category are drawn by code, not chosen: the products of a category in the order VR gave them, Python's `random.Random(20261228).sample(products, 8)`. Claude does not pick, and neither does VR. A drawn product that turns out not to exist is replaced by the next draw from the same seed. The products not drawn stay unused and unsearched, for a later test. The tool sees the category, the seller's title, the brand and a model number if the title has one; VR's source URLs are kept apart in `review/` and no code reads them. The key is written only for the drawn 40, and before anyone opens the tool's output.

**VR's list and the draw (2026-12-28).** VR gave 91 products (`review/20 products- old 5 categories.csv`: monitors 16, headphones 20, bookcases 15, apparel 20, furniture 20). Claude's check (`review/list_check.csv`): 10 are the same product as one in an earlier test, 4 are not a single product, 8 leave the exact product unclear, 7 are sisters of earlier products, and 62 source links are listing pages. **VR's decision:** drop the 14 clear cases by rule (same as an earlier product; not a single product), then draw. Drawn with `random.Random(20261228).sample(remaining, 8)` per category, in VR's order: `review/drawn_40.csv`, ids VM, VH, VB, VA, VF 1 to 8. Among the 40: 2 titles for VR to pin down (a size), 4 sisters of earlier products (kept, flagged), 26 with a listing link (VR finds the product's own page when writing the key; the tool never sees a link). The 37 products not drawn stay unsearched. **VR, 2026-12-28: "replace the two"** (the two titles with no size): the HEMNES bookcase and the Floyd bed were replaced by the next products of the same draw (a Bluewud bookshelf, a Castlery sofa). The 40 are in `validation/products_new.csv` (the helpers' list moved to `validation/products_new_helpers.csv`). VR's empty key sheet: `review/answer_key_run_e_to_fill.csv` (216 rows).

**Also before the freeze, by VR's yes (2026-12-28):** a weight written in two units is one weight ("27 kg 200 g" is 27.2); "skinny" is an allowed fit. No value changes on the earlier 85 (465 fields compared). The network port stays parked.

**ON HOLD (VR, 2026-12-28, D161):** the helpers' 40 products are not used. VR looks at them (`review/never_seen_products_picked_by_helpers.csv`) and gives a fresh list. Open then: who drafts the key for VR's list. Nothing below runs until VR's list, guess and signature are in.

**Why:** run D is "reached on studied products, not yet confirmed". Only products that the tool, Claude and VR have never looked at can confirm it.

**What would make it pointless:** products picked because they are easy. So the picking rule was written before anyone picked (D158), and half the products come from store brands or small makers.

**The ceiling:** this run cannot raise any number. It can only confirm run D or show that it does not hold.

**The setup, all decided by VR on 2026-12-28**
- 40 products, 8 in each of the five categories (D157). About 72 search credits.
- Picked by separate helpers by the written rule; the key drafted by the same helpers from the makers' own pages and sealed (D158). The helpers run on another model than the judge.
- Two rows from one set of searches: the tool as shipped (no copies) and with copies, test only (D160). About 5 dollars for the judge.
- VR checks by hand, in one merged pass: every value that went out with no person, every cell where tool and key disagree, 20 random others (D159).

| Run | What it can show | What it cannot show | What we do with the result |
|---|---|---|---|
| E. The frozen tool, once, on 40 never-seen products; as shipped and with copies | Whether "at least 95% right on what goes out with no person" holds on new products, on a hand-checked key. The coverage of the tool as shipped. What copies are worth | A rate for a real catalog of 100,000 products: 40 products, five categories, picked by a model. The after-review row: only part of the review list is checked. Anything about other categories | Out with no person 95% or better on the checked key, with at least 60 values out: "confirmed on new products" (changed from 80 before the signature: the key has 181 known cells, so the row as shipped may send out fewer than 80; with 60 out and none wrong the true error rate is still under 5%). The count and that bound are always printed. Otherwise: the numbers as they come, and "not confirmed". Nothing is fixed on these products afterwards |

**Order:** one development product through the new command first (not one of the 40; about 2 search credits and a few cents; VR's yes). Then the freeze commit (D154, D155, D156, D162 and the two fixes of 2026-12-28 included), written here: `3de44af` (2026-12-28). **One change after the freeze, declared:** the run stopped on a crash after the first 3 judge calls, before any output was written and before anyone had seen a value. Cause: the code that fills the evidence columns compared a rejected claim's empty value as a number (added with the cold-review fixes; no test had a rejected claim with a page). Fix, one line, in `validation/phase7.py`: skip that comparison when the claim has no value. It changes which evidence is shown, never a value or a route. Then every field of every category was pushed through the decision code with every kind of claim (16,080 made-up cases, no crash). The run goes on from commit `be713eb`. Then the run, once: `validation/run_set.py new E` and `new EC --copies`. Then the report on the key as it is, VR's check, the report on the checked key.

**Claude's estimate (before the run):** as shipped, everything written 60 to 70% coverage and 93 to 96% accuracy; out with no person 28 to 38% of key values, 95% right or better. With copies, 68 to 78% coverage; out with no person 35 to 45%. Lower than run D because half the products are store brands or small makers, which have fewer pages. Estimates, not measurements.

**The products and the key (2026-12-28):** 40 products in `validation/products_new.csv` (titles only), 8 a category, no brand from the earlier sets, 17 with a model number in the title. The key is sealed in `validation/labels/answer_key_new.csv` (local only; Claude joined the five files without displaying them): 216 cells, 181 known (26 of them marked doubtful by the helpers), 35 unknown and so not graded.

**What the helpers themselves reported (all five):** many big shops refused their automated reading (Target in part, Walmart, Argos, Currys, Best Buy, Home Depot, REI, Next and others), and they did not work around it. So the picks lean towards shops and makers whose pages can be read: all 8 bookcases come from two shops, 4 of 8 furniture from one, the headphones are mostly wired studio models, the apparel mostly UK. A product nobody can read gets no key either, so this cannot be fully fixed; the set is likely easier for a page-reading tool than a real catalog. Also: some key values rest on search-result excerpts because the maker's page would not load (furniture and monitors above all); three apparel values (how it closes) were read from a photo, which the tool cannot see; one bed's title names no size, so its size fields are unknown; two headphones are from German shops' UK storefronts and one apparel item from a store priced in euros (kept, flagged); the monitors' seller titles carry many specs.

**What makes the result weaker than it looks:** the lean towards readable shops described above; the products were picked by a model, not drawn from a real catalog; the key is drafted by a model and only partly hand-checked (the out values fully); 90 values out cannot tell 95% from 99%; one wrong value in 90 already makes it 99%, five make it 94%.

**Approved by VR, 2026-12-28:** the run on the drawn 40 with a ceiling of 140 search credits (all that is left this month; about 72 expected) and about 5 dollars for the judge. The run happens while VR writes the key; no value is shown and nothing is graded until the key is in.

**Costs:** about 72 search credits; about 5 dollars for the judge (spent so far 2.98 of 18); about 3 to 4 hours of local reading on the Mac; VR's check, about 2 to 3 hours.

**The run, 2026-12-28, 16:33 to 18:44 (nothing graded, no value opened; VR's key is not in yet).** Both rows ran for all 40 products: tag `E` as shipped, tag `EC` with copies. 63 search credits (77 left this month), 52 judge calls, 3.95 dollars (spent in all 6.96 of 18). Two stops, neither a result: the declared crash (above), and the local model server (Ollama) quitting at 18:25, restarted by Claude. Time: 2 h 11 min in all; the local model's reading 69 min (424 reads, median 9 s), downloads and page checks about 50 min, the judge 7 min, searches and the rest about 5 min.
**A second change after the freeze, declared, by VR's yes ("Fix that product", 2026-12-28).** For one product (VM6, the HP monitor) the deciding step had not loaded 19 pages the run had read: 19 country versions of the brand's site, which blocked us later in the same run; the loader then treated every page of that site as not available. **(Cause corrected 2026-12-29 by the code review: HP did not block us in this run. Two time-outs on HP pages in Phase 5 had been saved as "blocked", and the loader reads that old list while the live run does not. The fix and the claim that no other product changes both hold.)** Fix (`validation/agreement_replay.py`, `forget_blocks`): a page the run logged as passed is loaded again from its saved file, whatever its site did later. Commit `31e4142`, 1 new test. Checked with saved answers only: the other 39 products come out identical in both rows (432 fields compared). Then VM6 was decided again with one paid call (0.20 dollars; its request is the same in both rows, so the second was reused): 5 of its 7 fields changed in each row. The output as it ran before this fix is kept in `data/validation/run_e_as_run_before_loader_fix/`. Nobody had seen a value or the key. Spent in all 7.16 of 18 dollars.

**Run E: the final result, on VR's completed key (2026-12-28; 40 never-seen products, 219 graded values).** Report: `data/validation/run_e_report_final_key_2026-12-28.txt` (local). The provisional grade is kept below for the record.

| Row | As shipped: provisional | **As shipped: final** | With copies: provisional | **With copies: final** |
|---|---|---|---|---|
| Our rule alone, before the judge and the release rule | 66%, 88% | 64%, 88% | 74%, 84% | 73%, 84% |
| 1. Everything the tool writes (coverage, accuracy) | 69%, 95% | **67% (147), 94.8% (147 of 155)** | 74%, 97% | **73% (159), 97% (159 of 164)** |
| 2. Out with no person | 35%, 96% | **35% (76), 96% (76 of 79)** | 40%, 99% | **40% (88), 99% (88 of 89)** |
| 3. After review, at best, from the key (not a result) | 70%, 98% | 69%, 98% | 80%, 99% | 80%, 99% |

Per category as shipped, everything written: monitors 93% and 97%, headphones 89% and 92%, apparel 67% and 92%, furniture 31% and 92%, bookcases 26% and 100%. Products with every key value right: 15 of 40, 18 with copies.

**Verdict, in the words fixed before the run: confirmed on new products.** Out with no person is 95% or better with at least 60 values out, on a key VR completed. The bound: 3 wrong in 79 means the true error rate could be as high as about 10% (95% confidence); with copies 1 in 89, up to about 5%. As shipped it passes with no room: one more wrong value makes it 75 of 79, 94.9%, just under the bar.

**The final key** (`validation/labels/answer_key_run_e_final.csv`, local): a model's draft that VR went through and completed (all 216 cells); the sheet does not record which cells VR opened a page for. 193 known, 23 unknown. 13 cells differ from the provisional key. Three were Claude's mistake: one bookcase's inches were graded as centimetres. On 5 cells VR's value and the written rule disagreed and VR chose the rule (D166). Weak spots: VR had been told the 3 wrong out values before finishing, so the key is not blind on them; one of the three (battery life 30 or 45) rests on reading "longest playtime" as noise cancelling off, and if 30 were right the row would be 77 of 79; 10 cells on 2 products have no page noted, none of them an out value.

**Misses by step.** As shipped, 72: 47 no usable page (11 products), 13 the judge could not tell and no page gives it, 5 wrong on review (2 port counts), 3 wrong and out, 2 the judge refused though a page gives it, 1 port type not read, 1 turned away by our own check. With copies, 60: 20 no page gives it, 16 no usable page, 13 the judge refused though a page gives it, 5 our own check, 4 wrong on review, 1 wrong and out, 1 port type.

**Cells the key could not grade: 23.** The tool filled 10: 1 went out, 9 went to a person (the same counts in both rows). The one that went out, a monitor's colour "black", is supported by its quote, "Bezel Color Raven Black", with the maker's site among the sites that agree.

**What limits the goal now: pages, not judging.** No usable page costs 21 points of coverage as shipped, almost all in furniture and bookcases.


**An independent review of this grading (2026-12-29; one fresh reviewer told to break it).** All 216 key cells were compared with VR's sheet and every headline count was recomputed with separate code: **every count reproduces.** Its main claims were rechecked by the builder. What it corrected or weakens:
- **"95% written" is 94.8%** (147 of 155). It also leans on the declared loader fix: the output as it first ran grades 147 of 156, 94.2%; out 72 of 75, 96%.
- **The out row holds under every key correction the reviewer could justify:** between 72 of 75 (96.0%) and 77 of 79 (97.5%).
- **One value graded right is right by tolerance only:** VH6 weight, 385 against 386.2; the 385 is the older model's figure, though five other sites gave 386. Counted wrong, the row is 75 of 79.
- **One value graded wrong may not be:** VA4 fabric share. The title fits several product codes with different blends, and two checkers had said "unknown". The key is not changed after the result; without that cell the written row is 147 of 154, 95.5%.
- **Four right-looking values are not graded:** three monitor colours and one jacket fit, which two checkers confirmed on makers' pages and the final key calls "unknown". Graded, the written row is 151 of 159, 95.0%.
- **12 products, not 11, had no usable page in substance:** VF2's only passing page is another product, and the judge refused it.
- **A cause on our side, not seen before:** 33 downloads failed on a certificate check (Ashley, Ralph Lauren, Philips Evnia). Ashley's own site states the right weight for VF8, the sofa whose wrong weight went out. To Phase 8.
- **The evidence is thin where it matters least and most:** 60 of the 79 out values are monitors and headphones; furniture is 5 of 6. Ports count as several values each, so monitors are 35% of all graded values.

**Confidence against accuracy (run E, final key; added 2026-12-28 after VR asked: the Phase 7 report did not print it, a miss against the standard report).**

| How sure the tool was | As shipped: right of graded | With copies |
|---|---|---|
| Before the judge, level high | 33 of 35, 94% | 33 of 35, 94% |
| Before the judge, level medium | 61 of 68, 90% | 60 of 67, 90% |
| Before the judge, level low | 47 of 57, 82% | 67 of 88, 76% |
| Final: out with no person | 76 of 79, 96% | 88 of 89, 99% |
| Final: sent to a person | 71 of 76, 93% | 71 of 75, 95% |

The levels are in the right order (high above medium above low), so they carry information. But "high" alone is 94%, under the 95% promise, on only 35 values. The release rule does better than the levels: 96% out as shipped. The weakest group is "low and sent to a person": 39 of 44, 89%; every wrong value on the review list is in it. Sending values to a person is costly for what it catches: 71 of 76 were right already. Caution: the level is the one the pipeline gave before the judge; where the judge changed the value the level was not recomputed. The same table for run D (clean 40, with copies), printed by the report: high 19 of 19, medium 87 of 95 (92%), low 44 of 59 (75%); out 89 of 90 (99%); sent to a person 72 of 78 (92%).

**The 29 products that had at least one usable page (VR's question, 2026-12-28; a view, not the result: the 11 were set aside after the result was known).** 167 key values. Everything written: 85% coverage (142), 95% accuracy (142 of 150). Out with no person: 46% (76), 96% (76 of 79). Sent to a person: 66 right of 71, 93%. Blank: 17 key values, 13 of them on no page we read. 15 of the 29 products have every key value right, 8 more are one value short. So when the tool finds a page, it covers about 85%; the fall to 67% is the 11 products with no page.

**Why 11 products had no usable page (traced 2026-12-28 from the run's page log; read-only, nothing rerun).** 7 of the 8 bookcases, 3 of the 8 furniture products, 1 apparel product. Every one of the 11 had 20 or more search results; none had a single page pass.

| Cause | Products | Key values | What the log shows |
|---|---|---|---|
| The site refuses our download (403, 429, a wall) | 6 (VB1, VB5, VB7, VF3, VF7, VA2) | about 29 | Pottery Barn Kids, West Elm, AllModern and Wayfair, Maiden Home, Zara, Amazon, Walmart. The refusal came on the first request to the site, so it is not our pace. With copies 5 of the 6 get pages |
| The search did not return the product's page | 3 (VB4, VB6, VB8) | about 13 | Marketplace-style titles with no model number; the results are other products of the brand or search pages. For one of them the maker's site refuses us as well |
| The page's text sits inside scripts | 1 (VF4) | 5 | 19 pages of the maker downloaded, the exact product, and "not useful": 1.6 MB of file, 3,400 characters of visible text. In all of run E, 112 of 396 downloaded pages are built this way; most still pass, 26 do not |
| Our name check read the site's menu as the product name | 1 (VB2) | 5 | The maker's page for the right product line was downloaded and scored low: its name piece carries "category account cart help membership" |

So of the 21 points of coverage lost here (corrected 2026-12-29: counted from misses, not from all key values): about 12 sit behind sites that refuse us (not ours to get around, D30 and D123; copies are test only, D144), about 5 behind the search, about 4 behind our own page reading. Three more products passed with a single page (VF2, VF5, VF8).


**Run E: the provisional result, before VR completed the key (2026-12-28; 40 never-seen products, 220 key values).** Report: `data/validation/run_e_report_2026-12-28.txt` (local).

**What this key cannot see (VR, 2026-12-28; assumption 69).** The key holds what the maker's own page states, one page a product; the tool reads up to 20 pages. Where the key says "unknown" nothing is graded, so the score is narrower than it looks: no credit and no penalty for values the tool found elsewhere. At the rescore on VR's completed key: count the ungraded cells the tool filled, split by out and review, and spot-check the ones that went out.

| Row | As shipped (no copies) | With copies (test only) | VR's guess, as shipped | Claude's estimate, as shipped |
|---|---|---|---|---|
| Our rule alone, before the judge and the release rule | 66% coverage, 88% accuracy | 74%, 84% | | |
| 1. Everything the tool writes | **69% (151), 95% (151 of 159)** | **74% (163), 97% (163 of 168)** | 75 to 80%, 93 to 98% | 60 to 70%, 93 to 96% |
| 2. Out with no person | **35% (76), 96% (76 of 79)** | **40% (88), 99% (88 of 89)** | 35 to 45%, 95% or better | 28 to 38%, 95% or better |
| 3. After review, at best, from the key (not a result) | 70%, 98% | 80%, 99% | | |

Products with every key value right: 15 of 40 as shipped, 18 with copies. Per category as shipped, everything written: monitors 94% and 97%, headphones 89% and 92%, apparel 68% and 92%, furniture 31% and 92%, bookcases 29% and 100%.

**The key.** A draft by another model, given by VR. VR reviewed 13 products (73 cells). The other 27 products (143 cells) went to independent checkers who never saw the tool's output, with a second checker on every disagreement: 97 confirmed, 15 corrected by two checkers, 2 set to unknown, 1 unsettled, 28 could not be checked (5 products whose sites refuse automated reading; the draft value is kept and marked). 11 of VR's cells were written in VR's own words and are read into the allowed words by Claude, to be confirmed (`review/key_cells_for_vr.csv`). Final key: 194 known cells, 22 unknown (`validation/labels/answer_key_run_e.csv`, local only).

**The verdict, in the words fixed before the run.** The bar was: out with no person 95% right or better on the checked key, with at least 60 values out. As shipped it is 96% on 79 values, with copies 99% on 89. So the bar is met on the key as it stands. Not yet met in full: D159 asked for VR's own hand check of every value that went out; VR has checked 18 of the 80, independent checkers 56, and 5 rest on an unchecked draft value. And it is at the bar, not clear of it: as shipped one more wrong value would make it 95%, two would make it 94%.

**The three wrong values that went out as shipped:** a sofa's weight from the brand's own page (54 kg against the key's 64); a headphone's connection "wired" from 3 shops, where the product is wireless; a headphone's battery life of 30 hours from 5 sites, where the longest stated is 45. The last two are on sister models of earlier products. With copies only the battery life is left.

**The 69 values not right as shipped, by the step that lost them:** 44 on products with no usable page (11 of the 40 products), 13 where the judge could not tell and no page we read gives the value, 3 wrong and out, 5 wrong on the review list (2 of them port counts), 2 the judge refused though a page gives it, 1 port type not read, 1 turned away by our own check. With copies, 57: 21 no page gives it, 15 no usable page (4 products), 10 the judge refused though a page gives it, 5 turned away by our own check, 4 wrong on the review list, 1 wrong and out, 1 port type not read.

**What it says.** Accuracy holds on new products. Coverage does not: 69% as shipped against 81% on the clean 40 with copies, and the cause is access. 11 of 40 products gave no usable page at all, which is 20 points of coverage; copies bring 7 of them back. The four sister products were not easier: 3 of their 19 values were written wrong, against 5 of 201 on the new ones.

**VR's guess and signature** (typed by VR in the chat on 2026-12-28, copied word for word):
- Everything written - 75 to 80% coverage, 93 to 98% accuracy
- Out with no person - 35 to 45% of values, 95 % or better
- With copies
- Everything written - 78 to 82% coverage, 96 to 98% accuracy
- Out with no person - 40 to 45% of values, 95 % or better
- How sure: think so (VR, typed 2026-12-28: "I THINK SO is my confidence on the guess")
- Signed by VR on: 2026-12-28 (the typed guess is the signature). The run still waits for VR's product list (D161) and a key for it.

## Done criteria (gate 3: ticked against the real output before "done")
1. One command takes a product file and a field list and writes a filled file, a review list per value and a run report.
2. The report prints the three rows together and the product count per category and in total. It also prints how often each confidence level and each route was right (added 2026-12-28: run E's report left it out and VR had to ask. In the code since 2026-12-28: `phase7.py report` prints it for every tag, 2 tests.)
3. Spending is stopped in code at 18 dollars, and the spend is printed after every run.
4. Runs A to D are done as signed, D once, on a frozen commit.
5. The result is stated in the allowed words only, with the key as it is and the checked key.
6. The phase-end gate is done: a cold review, the parked list re-read with VR, where the limit sits with each miss labelled by step.
7. The 2-minute story, and the learning log, decisions, assumptions and session note are current.

**State of the done criteria, at the close, 2026-12-29:**

| # | State |
|---|---|
| 1 | Met. `validation/run_set.py` takes a product file; the fields come from the category's settings. Used live on one product and for run E's 40 |
| 2 | Met since 2026-12-28 (the confidence table was missing until VR asked) |
| 3 | Met. Spent 7.16 of 18 dollars |
| 4 | Met. Runs A to D as signed, D once on `cce2f52`; run E once on `3de44af` with two declared changes |
| 5 | Met for run E (a key VR completed; grading independently reviewed 2026-12-29). Run D only "with the key as it is": no person checked its key |
| 6 | Met. Misses labelled by step for runs D and E; the parked list went to Phase 8 as a whole (VR); cold review before run E, then independent reviews of its grading and of the later code (2026-12-29) |
| 8 (added 2026-12-29) | Met: `docs/phase7-results.md`, README and status updated. It was not on this list, and VR had to ask for it more than once |
| 7 | **Not met: the 2-minute story, moved to the next session by VR.** The decisions, assumptions, learning log and session note are current |
