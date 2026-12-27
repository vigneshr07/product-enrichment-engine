# Phase 6b plan: retrieval and reading fixes

## Where the phase stands (kept current; the one list)
**Closed as it stands on 2026-12-27 (D140).** Items 2 to 6 below move into Phase 7 (`docs/phase7-plan.md`); the smaller open items are on its parked list. The text below is the state at the close.

Goal: 90 to 95% coverage and accuracy, all categories together. Today: 75% coverage with saved copies (70% without), 87% accuracy, on products we have studied. Rule: work on the few big things first (80/20).

**The big items: these carry most of the gap** (order proposed by Claude on 2026-12-27 after the first half of item 1; VR has not confirmed it yet)

Findings behind the order: on the 40 clean-test products the gap is 49 of 199 values, 36 of them on pages we already have (23 wrong, 13 lost). On the 45 newer products, reading all results gave +5 points coverage and -5 points accuracy. 18 of the 85 products have no usable page.

| # | Item | Size | State |
|---|---|---|---|
| 1 | Check "read all results" on the 85 earlier products | | **Done 2026-12-27:** coverage 68% to 74% on the 85 (newer 45: 58% to 63%, accuracy 87% to 82%; older 40: 81% to 88%, accuracy 96%). D137's bar passed: 148 of 150 trusted values right |
| 2 | **Which page and which value to believe.** One free test on saved pages of three ways to decide: today's rule, agreement between sites, the agent as judge (VR's idea: it sees the values and where each came from). Covers pages for another product or version, and whom to believe when pages disagree | 23 wrong on the 40, 37 on the 45 | Pending: **to discuss with VR first** |
| 3 | Build the winner of item 2, with review per value (D136) and the agreement rule in three tiers (D138, which changes D137): trusted, sampled 1 in 5, to a person | Review: 57% of filled values to about 44% | D136 and D138 decided; build after item 2 |
| 4 | **Products with no usable page** (18 of 85): 9 blocked, 7 where the search returned no right page in its top 5, 2 lost to our title filter. Ways in: remove the title filter (**on hold, VR decides**); saved copies (needs the terms answer); a second search in other words (the agent, a few credits); another search provider (not compared) | 36 values on the 45, 9 on the 40 | Pending |
| 5 | Values lost in reading or in our checks though a page states them. General causes only (for example the quote check failing on a copy's text); no wording lists, no port-count fixes | 13 on the 40, 31 on the 45 | Pending: size first |
| 6 | Confirm everything on new products, once, after items 2 to 5 are built | | Pending; 100 more credits approved by VR |

The phase stays open until these are done (VR, 2026-12-27). Phase 7 after that. No item is case-specific; the guards are written into items 2 and 5.

**Smaller items**

| # | Item | State |
|---|---|---|
| 7 | Spec counts for the five products: today's pages against all 20 | Pending (owed by Claude) |
| 8 | Key specs per category plus open columns (VR's idea; spec names must be merged first) | Pending |
| 9 | Terms for the provider's saved copies: a written answer before anything beyond testing | Pending |
| 10 | The Phase 6 verdict: agent or fixed pipeline (now about a tie) | Pending: waits for items 1 and 2 |
| 11 | Close the phase: the story, the learning log, VR's explain-backs | Pending |
| 12 | Housekeeping: park the project-detail quiz items; push the local commits (needs VR's yes) | Pending |

**Done**

| Item | Result |
|---|---|
| Batches 1 to 4 (walls, match score, title to the reader, lost values) | Built 2026-12-26; +15 values on the products they were written from |
| Free checks and the blocked-site probe | Done 2026-12-26; three ideas dropped |
| Third party's copy route and what the agent is shown | Built, test only |
| The clean test on 40 products | Done 2026-12-27: 42%, 54%, 58% coverage; the 6b fixes carry over to monitors only (`docs/phase6b-results.md`) |
| The 20-page test (VR's idea) | Done 2026-12-27: 55% to 70%, 75% with saved copies (`docs/phase6b-20pages.md`); now the default (D135) |
| Agreement between sites, measured | 3 or more agree, none against: 61 of 61 right. Not built |
| The 23 wrong values by cause | 17 are "is this our product, and whom do we believe" |
| Five products side by side | Done; pages state far more specs than we ask for |
| Three monitor key cells | Settled with VR |

**Parked:** the agent's other 15 clean-test products; the provider's extract call (no gain over saved copies). **Later:** the LangGraph toy, Phase 7, Phase 8.

Status: **signed off by VR on 2026-12-26** ("I sign off Phase 6b, go ahead and implement all the batches"), after step 0 ran. Built so far: see "Progress" at the end.
VR on the call: "do all the improvements", after going through the extraction step by step. Where each finding comes from: `docs/phase6-results.md`, sections 9 to 11.

## What limits the numbers today (rule 10, measured)
The agent's 126 missed values on the fresh 45: sites that block us or nothing found 38; reading 18; our code lost a right value 14; the seller's title misread 5; page choice at most 11; no read page states it 27; another version's page 6; key arguable 7. Of its 157 downloads, 87 were rejected: 25 walls, about 40 predictable before the download, 6 our product wrongly turned away.

## Step 0: one-product tries before anything is built (VR, 2026-12-26; rule 17)
VR: last time the numbers that said "this will not help" came after the build. So each change whose effect is not already known gets a try on one product first, from saved pages, with the local model. No credits.

| Try | On | Counted by hand | Stop if |
|---|---|---|---|
| The reader is given the title | Herman Miller Aeron, Size B (5 saved pages) | Of width, height, depth, weight: how many come out as Size B's | 0 or 1 of 4 |
| A second look at blank fields | HP 734pm, ports only | Of USB-A 5, DisplayPort 2, USB-C 2, Thunderbolt 2: how many right | 0 or 1 of 4 |
| The product data block | 3 products with values no page states | How many missing values the block holds | 0 |
| Pages wrongly turned away | The 6 rejected by the match score and the 5 thin ones | How many missing values they state | 0 |

**Needs no try, the hand-check already is the proof:** walls (25 counted), results that can never pass (counted), the 14 values our code lost (the reader's own answer is right in each), the 5 title sizes. A replay confirms them exactly.

### Step 0 results (2026-12-26, saved pages, local reader, no credits)

| Try | Result | Decision by the rule above |
|---|---|---|
| The reader is given the title | **Works.** On all 5 Aeron pages it now takes Size B (before: A or C). Against the key: width, height and weight right, depth a near miss (the page gives a range, 27.5 to 28.3 in, and the low end was taken). 3 of 4, from 0 of 4. The title alone is enough; the extra instruction line changed nothing | Build (batch 3) |
| A second look at blank fields | **Fails.** Asked again for ports only: the same answer, word for word (0 of 4). With the page cut down to its port lines: USB-A 5 right, DisplayPort, USB-C and Thunderbolt still 1 each (1 of 4) | Dropped. #59 broke for this reader |
| The product data block | **Fails for values:** on the 10 products with one, it held none of the missing values. It holds part numbers, barcodes and which version a page is for (Herman Miller: "Size C - Large") | Dropped for values. Kept as an idea for the version check |
| Pages wrongly turned away | **Works:** three of them state 12 missing values (ViewSonic's own sheet in Turkish 7, ercol's own product page 3, a spec site 2). The 5 thin pages state none; Shure's "268 g" was only in the search snippet, the page came back empty | Build the match score and collection fixes (batch 2). The "2 fields" change is not built: no gain shown |

Predictions (rule 3): VR "all four work, think so": 2 of 4. Claude "title, second look and turned-away pages work, the data block is weak, think so": 3 of 4.

Also seen in the tries, added to batch 4 to look at: a right value thrown away because the reader's quote joins two places ("Product Weight (kg) Size B - 18.6 kg", "41 lbs"); "16¾" read as 16 when the unit sits in the label; which end of a range counts. Herman Miller's own pages give three different widths for Size B (71.9, 68.6 and 65.8 cm), so pages of one brand do disagree.

## The work, in batches
Every change goes behind its own switch in `enrichment/fixes.py`, for both versions (D125), with tests. Core rules are VR's to confirm before they are built (rule 1); Claude's proposal is given for each.

| Batch | Change | Aims at |
|---|---|---|
| **1. Stop wasting pages** | A wall is called a wall (Amazon's "continue shopping", "client challenge", a page with no brand and almost no text): the site is marked, and it costs no page | 25 downloads |
| | Results that can never pass are not listed: "review" and similar in the result's title or address, Pinterest, Facebook, YouTube | about 28 downloads |
| **2. Stop turning our own product away** | Match score: "Short-Sleeve" equals "Short Sleeve"; a title in another language is judged on the model number and brand; a second model number on the page halves the score only when ours is missing | 5 pages, 9 values |
| | The collection rule no longer catches a product page that sits under a collection address (ercol) | 1 page, 3 values |
| **3. Read better** | The page reader is given the seller's title, and told to take the size or version named in it | 5 values |
| **4. Stop losing right values** | Checks: "80+ hours", "100 小时", "5120-by-2880", "five" shelves, width, depth and height given with labels, a main color next to a second one | 6 values |
| | Combining: a longer port list is not replaced by a shorter one from a better-ranked page | 5 values |
| | "Never mentioned means no" on the brand's own pages (Shure, Koss, Grado) | 3 values |
| | A bare size in the seller's title ('76" Bookcase') is not read as the width | 5 wrong values |
| **5. What the agent is shown** | The full result title and the search snippet; its rules say which pages our code rejects; it is told when a page was a wall | page choice |

**Batch 6, added by VR on 2026-12-26 ("add all five"), each starting with a one-product try:**

| Change | First try | Needs |
|---|---|---|
| The search itself: today always the title plus "specifications"; the agent's own searches were narrow | Other wordings for one product with no usable page, counted by usable pages found | Search credits: VR's yes first |
| The search snippet as a source of values when the page comes back empty | Shure SRH440A: the snippet says "Weight. 268 g" | Nothing: snippets are saved |
| Pages in other languages | ViewSonic's Turkish sheet read by the reader (7 missing values on it) | Nothing: the page is saved; after the match score fix |
| Certificate errors (Walmart, Ralph Lauren): our setup or a refusal? | One download of each with the certificate details printed | Network: VR's yes first |

**The blocked-site route (a third party's copy, D124) is not part of Phase 6b.** VR, 2026-12-26: it "stays a separate step and needs a separate plan and implementation". No credits are spent on it until that plan exists and VR says go.

**VR's calls, with Claude's default if VR says nothing:**
1. Review pages: stay rejected. A try at "blank fields only, low, always reviewed" comes after batch 4, as its own measured step.
2. The "half the words" filter before the download: stays as it is; batch 1 removes most of what it lets through.
3. The agent keeps its limit of 5 pages; walls and failed downloads stop counting against it.

**For later, to revisit (VR, 2026-12-26):** the "half the words" filter (a free replay on saved searches shows what a stricter cut would cost); a second look with a stronger reader or on a cut-down page; reading the search snippet as a source when the page comes back empty; the data block for the version check.

**Not in this plan:** the blocked-site route (see above); a bigger model; the three-version test.

## What this test can show (rule 18, for VR's sign-off)
The test after each batch: both versions replayed on the old 40 and the fresh 45 from saved pages and saved model answers, switch off against switch on. No credits. New model calls only where a prompt changes (batch 3), on the local model.

- **(a) The most it can gain:** on the fresh 45, about 37 values for the agent (reading 18, code 14, title 5) and a similar number for the fixed pipeline; plus whatever the roughly 12 newly accepted pages hold, which is not known. Freed pages can add at most the 11 "page choice" values, and only in a new agent run.
- **(b) What differs between the two sides:** one switch. Everything else is the same code, pages and answers.
- **(c) Is the result already decided? Largely yes.** Every fix is written from these 85 products, so the replay will show a gain almost by construction. D121 and D122 gained 18 values on the products they were written from and 6 on new ones. The replay is a safety check: no right value lost, no new wrong one, the intended values gained. It does not measure the size of the gain.
- **(d) What each result makes us do:** a change that loses a right value or adds a wrong one is fixed or dropped. A change that gains what it aimed at stays on. The size of the gain is measured once, at the end, on **new products nobody has looked at**: about 30 products with a hand-made key, about 90 to 130 search credits, with its own rule 18 section and VR's prediction first.

**Not replayable for free:** the agent's own choices. Once its list changes (batches 1 and 5) it decides anew, so it needs a real run: downloads, and credits for its own searches. That run is part of the clean test at the end, not of the replays.

## Done when
1. Each change has a switch, a test, and a replay line: values gained, right values lost, new wrong values, per set.
2. No change stays on that loses a right value without VR's yes.
3. The clean test on new products has run once, for both versions, with the full standard report per category (rule 19).
4. Explain-backs for the core changes (rule 12): wall detection, the match score, the second look, combining. **Moved to later by VR (2026-12-26): they stay on the revisit list and no longer hold up the phase.**

## Assumptions this leans on
- #54: the fresh 45 are no longer a clean test. Now certain: they become a second dev set.
- #58: the agent can choose from a title and a site name. Doubtful; batch 5 changes it.
- D125 (VR, 2026-12-26, changes D102): one set of tools and rules for both versions, every fix in both; the flow may differ. The fixed pipeline uses a new tool by a fixed rule (a second look at every blank field), the agent decides when (which field, which page, whether at all). So the clean test at the end can compare rule against judgment. The verdict stays open until then.
- New, #59: a second look at blank fields by the same small model finds values it missed the first time. Not tested; one product first (HP 734pm ports).

## Progress
- 2026-12-26: step 0 done (4 tries). D125 recorded. Batch 1 started.
- 2026-12-26: **batch 1a built** (switches `walls` and `free_failures`; `tests/test_walls.py`, 14 tests; 363 pass in all). A wall or an empty shell is named as one, the site is left alone for that product only, and walls and failed downloads cost no page (the first 5 per product). On the 447 saved pages: 63 walls and 30 empty shells found, none of the 201 usable pages caught. Not done yet: the replay of both sets with the switches on and off, and batch 1b (results that can never pass).
- 2026-12-26, later: **steps 4 to 8 of the plan** (VR: "do these steps in order, then stop"). How the replays are run: the fixed pipeline with `validation/round_b.py --offline --read all`, the agent's opened pages with `validation/replay_agent.py`; both baselines reproduce the recorded scores exactly (fixed 144 and 179, agent 150 and 173).

| Step | Switches | Fixed pipeline, right values (fresh 45 / old 40) | Agent's opened pages (fresh 45 / old 40) | Right values lost | New wrong values |
|---|---|---|---|---|---|
| Baseline | | 144 / 179 | 150 / 173 | | |
| Batch 1a: walls, free failures | `walls`, `free_failures` | 144 / 179 | 150 / 173 | 0 | 0 |
| Batch 1b: results that can never pass | `skip_hopeless` | 144 / 179 | not replayable (its list changes) | 0 | 0 |
| Batch 2: our own product not turned away | `joined_words`, `code_in_name`, `deep_collection`, `rich_stop` | 148 / 180 | 153 / 175 | 1 (old 40, fixed: Nilox refresh rate 144 to 165) | 0 |
| Batch 4: values our code threw away (title still off) | `more_wording`, `fuller_counts`, `title_size` | 157 / 182 | 161 / 177 | 0 | 3, all from `fuller_counts` in the agent's pages (USB-C upstream 1 for the key's 2, twice; HDMI 2 for 1 on the Philips) |
| Batch 3: the reader is shown the title (on top of batch 2, without batch 4) | `title_to_reader` | 148 to 148 / 180 to 179 | 153 to 156 / 175 to 174 | 4 on the fresh 45 in the fixed pipeline, more on the old 40 | 0; wrong values fall (fresh: 27 to 25 and 25 to 22) |

- **Batch 1 changes no value in a replay.** It relabels: on the fresh 45, 27 walls and 26 empty pages that were "not our product", and 32 fewer pages looked at. The page slots it frees land on pages that were never downloaded (47 more "not saved" tries), so its gain can only show in a live run.
- **Batch 2 was built twice.** The first version lost 5 right values and added 3 wrong ones in the fixed pipeline: joining every pair of neighbouring words raised scores enough to end the search early on thin brand pages; a model number in the address alone let a Safco file cart in for our bookcase; a sister product under the same collection (a desk) passed because our name sits in that page's menu. Reworked: only our own hyphenated words are joined, the model number must be in the page's own name and gives 0.6 (accepted, not "strong"), a page under a collection must name our product in its address, and a strong brand page that mentions under 3 of our fields no longer ends the search. Of the 12 values aimed at, 3 came out right (ercol's sizes); ViewSonic's Turkish sheet no longer passes (its own name does not carry the model number) and gave 1 of 7 when it did.
- **Batch 4:** 7 of the 19 values aimed at are right now. Checks 5 of 6 ("80+ hours", "100 小时", "5120-by-2880", "five" shelves, three labelled lengths next to a weight); combining 2 of 5; the 3 "never mentioned means no" and the "Black, Silver" color are not built (they change rules VR set: D76, D122); the 5 title sizes are not made right but 2 of them are no longer unseen (low, so reviewed). It also gains values it did not aim at (3 ports on the Dell P2425H, shelves on the ercol unit).
- **A side effect to decide (VR):** with "five" shelves accepted, the John Lewis shelving unit (NB4) has no rejected field left, leaves review, and its 3 doubtful sizes from a second-hand ad go out unseen (unseen wrong values: fixed 4 to 5, agent 2 to 3). The review rule had caught it by accident.
- **For VR's yes or no (the plan's rule: no change stays on that loses a right value or adds a wrong one without it):** `code_in_name` (+2 right and 1 lost on the Nilox in the old 40), `fuller_counts` (+7 right, +3 wrong), and `title_to_reader` (as many lost as gained).
- **Batch 3 is not safe to switch on as it is.** It does what it was built for: the Aeron's width and height and the Saarinen table's width come out for the right size, and Grado's wearing style is read. But showing the title changes how the reader answers on other pages too. Fixed pipeline, fresh 45: 4 gained, 4 lost (the Dell P2425H's HDMI and DisplayPort counts, Skullcandy's noise cancelling "no", Brooks Brothers' 100% cotton). Old 40: one bookcase loses its three sizes, another's depth changes. Net: 0 and minus 1 for the fixed pipeline, plus 3 and minus 1 for the agent's pages. 190 pages were read again by the local model, 44 minutes. Not analysed yet: why each lost value was lost.
- Predictions (rule 3). Batch 3, net change on the fresh 45 in the fixed pipeline: 0. VR "fewer right, think so": not fewer there, but fewer on the old 40, and as many lost as gained; Claude "0 to 3 more, guessing": right by the letter. VR's doubt was the better read. Batch 1a replay: VR "1 to 5 more right, think so", Claude the same, "guessing": both missed (0). Batch 2, of 12: VR "4 to 6, think so", Claude the same: both missed (3). Batch 4, of 19: VR "8 or fewer, think so": right (7); Claude "9 to 13": missed.
- 2026-12-26: VR's calls. `code_in_name` stays on (D126). `fuller_counts` stays on, with such a port list always low and reviewed (D127).
- 2026-12-26, title to the reader, cause found (VR: "off, find the cause"). Of the values it lost: two were lucky ones (Skullcandy's "no" from the quote "no data"; Brooks Brothers' 100% from a list page), the Dell P2425H's two ports were lost in combining and are covered by `fuller_counts`, and the Bush bookcase's three sizes fell to a backslash the reader wrote before the inch mark, fixed by the new switch `plain_quotes`. **Everything on, against everything but the title:** fixed pipeline 157 to 159 (fresh 45) and 182 to 185 (old 40); agent's pages 161 to 164 and 177 to 179. Right values lost: the two lucky ones, fixed pipeline only. Waits for VR's yes.
- **All of Phase 6b so far, baseline to everything on** (right values, fresh 45 / old 40): fixed pipeline 144 / 179 to 159 / 185; agent's opened pages 150 / 173 to 164 / 179. Coverage on the fresh 45: 52% to 58% and 54% to 59%. 389 tests.
- 2026-12-26: VR: the title to the reader is switched on (D128). Open: the John Lewis unit (NB4) going out unseen.
- 2026-12-26: the certificate-error item is taken out of batch 6 (VR asked why it came back). D33 already decides it: a site's own certificate fault is treated like a block, and D69's test found HP's to be the server's fault. Today's cases are other sites with the same error (ralphlauren.com 14 pages, a Walmart redirect link 5, two more), not the old fix failing. Also withdrawn: the ad-site list (case-specific). VR: no more case-specific fixes.

## The rest of the phase, as signed off by VR on 2026-12-26 (evening)
VR: "that is 6, 7, 8, 9, batch 5, 6, and the clean test", after asking that each be checked for being case-specific. No more case-specific fixes (VR; `CLAUDE.md` rule 20).

| Item | Case-specific? | What is agreed | State |
|---|---|---|---|
| 6. How values are checked | No | A free try: values our rules reject go to the local model for a second opinion; count right values rescued and wrong ones let in. Dropped if it lets wrong values in | Not started. Guess taken |
| 7. "Never mentioned means no"; "Black, Silver" as a color | Partly; yes | Left as they are | Closed |
| 8. The blocked-site route (D124) | No | Its own plan, with a one-product probe first (at most 2 credits, VR's yes) | Not started. Claude proposes it goes first: it is the largest block |
| 9. The "half the words" filter | No | A free count on saved searches of what a stricter cut loses and saves | Started; the count script returned nothing and needs fixing. Guess taken |
| Batch 5: what the agent is shown | No | Full title, snippet, why a page failed | Not started |
| Batch 6: search wording; the snippet as a source; other languages | No | Each starts with a one-product try or a free count; search wording needs VR's yes for credits | Not started. Guess taken for the snippet count |
| Certificate errors | Closer to case-specific | Taken out: D33 covers it | Closed |
| Second-hand ad pages (NB4 goes out unseen) | Yes | Left as it is; the ad-site list is withdrawn | Closed |
| The clean test, last | No | Once, after everything is built. Claude's suggestion, not yet agreed: about 20 unused test monitors with their key, plus about 20 new products in the other categories | Not started |

**VR's guesses for the three free checks ("guessing"):** a 70% word filter loses a few usable pages (1 to 5); snippets state 0 to 5 of the about 100 missing values; the second opinion rescues almost nothing. Claude: over 5 lost; 6 to 15; rescues right and lets in a few wrong ("think so").

**Size of the gap (rule 20, 2026-12-26):** agent's pages 164 of 276 right (59%); the goal of 95% is 262; the gap is about 98 values. In it: blocked sites or nothing found about 38, no read page states it about 27, reading and checking still left about 15, page choice at most 11, key arguable or another version about 13. Best case with everything working: roughly 75 to 80%, not 95%. Whether 95% can be reached by reading shop pages at all is a product question for VR.


## Results of the free checks and the probe (2026-12-26, evening)

**Order changed by VR (80/20 principle):** the blocked-site probe first, then the rest of the package; no scored run until everything is built; explain-backs move to later; Claude works through to the clean test alone.

| Check | Guess | Result | So |
|---|---|---|---|
| Blocked-site probe, NB1 (2 credits) | none taken | The search can return each result's page text at no extra credit; all 20 results came with it, also Crate & Barrel's own pages, which refuse us. NB1's own product page is not among the copies held. A designer shop's page (Havenly, not blocked) states width and height right; its depth is 14.5", the key says 20.5" | The route works as a source, not for every product. Text is cut at about 10,000 characters |
| 70% word filter instead of 50% | VR 1 to 5 usable pages lost; Claude over 5 | 20 of 188 usable pages lost, 61 useless downloads saved | Dropped |
| Missing values stated in saved snippets | VR 0 to 5; Claude 6 to 15 | About 40 of the 112 not right (read by hand, right product only; someone who knows the key reads generously) | The largest finding: pages we pay to find already state them, and we do not read them |

**What this means:** the page text that comes with a search reaches both big blocks at once: sites that refuse us (38) and values no read page states (27).

**Seen, not built (touches 2 of 45 products, VR's rule on small fixes):** a brand written "Crate and Barrel" does not match "Crate & Barrel", so good results are dropped before they are opened.
| Local model as a second opinion on values our checks reject | VR almost nothing; Claude rescues some, lets in a few wrong | It says "supported" to 21 of 23, also to "No Pocket" as a closure. 13 right, 3 wrong (sizes with stand); most of the right ones were already filled from another page | Dropped, as agreed: it lets wrong values in and cannot tell them apart |
| The reader on a page in another language (ViewSonic's Turkish sheet) | none taken | The reader reads it: refresh rate, resolution, panel type and 2 port counts right. Our checks then reject the size ("inç") and the dimensions ("Stant Hariç"), and the match score turns the page away (0.2) | Not built: the fix would be word lists per language (a small fix), or a translate step (a design change). Left open |
| The provider's page-extract call, 5 pages on sites that refuse us (0 credits charged) | none taken | 3 came back in full (15,000 to 22,000 characters, with the sizes), 2 failed | **Not used.** It may fetch the page for us now, which is more than "a third party that holds a copy" (D124). VR's call (D131) |

## Built after the checks (2026-12-26, evening)
- **`third_party_copy`, test only (D124, D131):** when we could not get a page (the site refuses us, a wall, a failed download), what the search provider already holds of it is judged by the same checks: the passages it matched to our search, and the start of its saved page text. Saved copies only; the provider is never asked to fetch for us. A copy is never "high", never feeds "never mentioned means no", and costs a page only when it passes and is read. "all" never turns it on; it must be named. This also covers "the snippet as a source when the page comes back empty" from batch 6.
- **`agent_sees_more` (batch 5):** the agent sees each result's whole title and the start of what the page says, and its rules name what our checks turn away. It was already told why a page failed.
- **Batch 6, search wording:** not run. "Nothing found" is 5 of the 98 missing values; the credits go to the clean test.
- 408 tests pass (`tests/test_copy_6b.py`, 19 new). With the new switches off nothing changes.

## The clean test (signed off by VR, 2026-12-26)
**Products: 40.** 30 that nobody has worked on (7 headphones, 8 bookcases, 8 apparel, 7 furniture), picked by a separate helper, which also made their key from the makers' pages and never saw our code, runs or pages (assumption #60). And 10 held-out test monitors drawn at random (seed 20261226) from the 90 that no Phase 5 or 6 run has used, with Icecat's key as in Phase 4. `validation/make_clean_set.py`. Credits: at most 150 in all (VR).

**The 10 monitors are held out, not untouched** (corrected 2026-12-27, found by review). All 100 test monitors were scored in Phases 3 to 4b, about two dozen times; 4 of these 10 had a value hand-checked in Phase 4, and two engine rules cite their cases. No 6 or 6b rule was written from them. So the monitors and the 30 new products are reported on separate lines, and only the 30 are a clean level.

| Run | Version | Rules |
|---|---|---|
| A | Fixed pipeline | Phase 6 rules (the 25 switches of the Phase 6 final run) |
| B | Fixed pipeline | Today's rules (all 6b switches) |
| C | Fixed pipeline | Today's rules plus the third party's copy (test only) |
| G | Agent | As C, plus what the agent is shown |

All four share the same searches, made once before the first run. Order per category: C, B, A, G.

### What this test can show (rule 18)
- **(a) The most each can gain.** B over A: on the products the fixes were written from they gained 15 of 276 values (5 points), about 9 of them case-specific, so on new products expect 1 to 3 points. C over B: at most the values on pages we could not get, 38 of 276 (14 points) on the fresh 45; the provider's text is cut at about 10,000 characters and the one probe product gave 2 of 5, so expect a few points.
- **(b) What differs.** A, B and C differ only in switches: same searches, reader, page budget. G differs from C in who chooses the pages and searches.
- **(c) Is the result decided by the setup?** B against A and C against B: no, the products are new. G against C: likely a tie again, as in Phase 6 (same tools); it runs because the agent now has more to choose from. Two things lean the numbers up: the monitors come with a description and a model number, and the helper may have picked products whose makers publish specs (it was told to pick before looking anything up).
- **(d) What each result makes us do.** B no better than A (under 3 points, D51): fixes of that kind do not carry over, and we stop making them. C well above B: check the terms (assumption #57) and decide on the fuller text (D131). C about equal to B: this route does not open the block, so the next talk is about another data source or the goal. Best run under about 65%: reading shop pages does not reach the goal on new products, and the direction talk with VR comes before more building.

**Predictions (rule 3), before any run.** VR: the best run reaches under 55% coverage (how sure: not said). Claude: best run 55 to 62% coverage, accuracy 82 to 88% (think so); B over A 1 to 3 points, a tie (think so); C over B 3 to 6 points (guessing); G within 3 points of C (think so).

### The key for the 30 new products: how doubt is settled (written before any score was seen, 2026-12-26)
The helper delivered 150 key cells for 30 products: 139 known, 11 unknown. It flagged 17 of its own values as doubtful and 4 as open to two readings, and it read 36 only as search-engine text because the site refused it. Three titles were corrected and one product swapped because the title as first drawn did not exist (CB2, CB8, CA4; CB3). `validation/labels/clean_new30_key.csv` stays as delivered.

1. **Second pass, blind.** One checker per category looks every value up again from the titles alone, without seeing the helper's values.
2. **Agreed values are graded as they are.** Lengths within 1 cm or 1%, weights within 2%, hours within half an hour, everything else equal.
3. **An adjudicator settles the rest:** values the two passes disagree on, values only one of them found, and every value the helper marked doubtful. It sees both readings and their sources. One value if the maker's own page or two independent sellers settle it; otherwise "unknown", which is not graded.
4. **The 4 values open to two readings** under our field definitions are not graded.
5. **Headline scores use this final key.** A second line gives the scores on the helper's key as delivered, so the effect of the key is visible.

The 10 monitors keep Icecat's key with our corrections, as in Phase 4.

**Fairness between the four runs, known before scoring:** all runs weigh words from the first searches only (fixed while the first monitors run was going, before the second started). A site that refuses us in the first run is remembered, so later runs skip it at no cost; with Phase 6 rules a refusal would have cost a page, so run A is helped a little and the gain of B over A is, if anything, understated.

### The first attempt, and what an independent review changed (2026-12-27)
The first attempt (tags `cleanA` to `cleanG`) ran the monitors' four runs and the headphones' first run. Meanwhile an independent review of the new code ran: four reviewers, each finding checked by a second one who tried to disprove it. It found that the four runs were not comparable and that the copy route did not do what this plan said. The attempt was stopped and is not used.

| Found | Size |
|---|---|
| Later runs did not meet the same web as the first one. A site that refused the first run was "already known" and cost the later runs nothing, and a download that failed once was tried again by the later runs | On monitors the Phase 6 rules run was helped by 5 right values, 6 points |
| A copy that passed took one of the 5 pages and stopped the second search, so "today's rules plus copies" read fewer of our own pages than "today's rules" | On monitors: 17 own pages against 24 |
| All 4 right values the copies added on monitors came from one spec sheet that we can download ourselves; its site had been left alone for that product after one empty page. Copies from sites that really refuse us added none | 4 of 4 |
| The scorer would have scored a run that was cut short as if it were complete, and two scorings with two keys would have overwritten each other | Not reached |
| The 10 monitors were called "products nobody has worked on" | Wording, corrected above |
| Three monitor key cells look wrong against the makers' own documents: the Philips 245P2EB's resolution (the leaflet and the Phase 4 hand check say 1920x1200, the key 1920x1080), a size given with stand, and a refresh rate that is the overclocked one | 1 right value more in every run; **VR's call**, the golden set is not changed here |

**Changed before the rerun (tags `clean2A` to `clean2G`). Nothing was changed for a product, category or field.**
- **The same web for every run.** Each address's first outcome in the test (a page, a refusal, a time-out) is recorded once and replayed to every run as if it had happened to that run: the same answer at the same cost. Each run's memory of refusing sites starts from what was known before the test (`steps.Pages`, `data/validation/clean_outcomes.csv`). The order of the runs no longer matters.
- **A copy comes on top of our own pages, never in their place.** Fixed pipeline: our own pages are found, counted and read exactly as without the switch; then, only while a field is still blank, the copies of the results we could not get are judged, and at most 3 that pass are read. Agent: when its own look at a result gives no page, the copy is read; it costs none of the 5 pages, at most 3 per product.
- **Among pages that are not surely our product, our own download is believed before a copy.**
- **The report splits copies by why we had no page of our own:** the site refuses us; a wall or an empty page (site left alone for that product); the download failed. Only the first group answers "does this route open blocked sites".
- **The scorer stops** when a key product has no row in a run, and keeps two keys' grades apart.

**First attempt's monitor numbers, for the record** (86 key values, runs not comparable): A 41 right, B 58, C 61, G 65.

**The agent's run:** the credits do not cover the agent's own searches for all 40 products (it used 1.8 per product on monitors). It runs on as many products as the credits left allow, the same number per category in id order, fixed before it starts; the comparison of the agent with run C is then made on those products only.

## The 20-page test (VR, 2026-12-27)
**VR's idea:** one search credit buys 20 results, and the ranking sees only titles, snippets and addresses, never the page. So read them all instead of a few. Downloads cost no credits.

**Found on the way:** the fixed pipeline stopped at the first strong brand page if it *mentioned* 3 of our fields, before anything was read (12 of 40 products). On the 40 products 650 results passed our filter and 382 were never opened. One-product try (CA3, Helly Hansen jacket): 0 of 5 right as it was, 4 of 5 with 5 pages, 4 of 5 with 20.

| Run | What changes |
|---|---|
| clean2B | Today's rules, as scored |
| P5 | No early stop: up to 5 pages |
| P20 | No early stop: every result that passes the filter |
| P20X | P20 plus the provider's page-extract call for pages we could not get (test only), as far as the 25 credits left allow; its effect on its own line |

Same searches, reader, checks and combining rules in all. Also reported: **how many key values the pages state at all** (the ceiling of this route), next to how many we got.

### What this test can show (rule 18)
- **(a) The most it can gain.** clean2B has 109 of 201 right. Of the 92 missing, 27 have no usable page and 9 are on no page we read: 36 that more pages can reach directly (72% coverage). 13 are on a page but not read, 27 were rejected by our checks, 16 are wrong; another page may help some of them.
- **(b) What differs:** only how many pages are opened. When pages disagree the brand's page still wins; how many pages agree is not used yet.
- **(c) Already decided?** A gain is likely: the stop rule was found on these products. So this is not a clean score; the size, the wrong values and the ceiling are the open part.
- **(d) What each result makes us do.** P20 clearly above P5: read all results. About equal: 5 pages without the early stop is enough. Wrong values up: use agreement between pages before reading more. Ceiling under about 85%: search results alone do not reach the goal, another source is needed.

**Signed off by VR (2026-12-27), extract call included.** Guesses for P20 coverage (54% today): VR over 70%; Claude 60 to 65% (think so). Before scoring, three monitor key cells were settled with VR's yes (`data/golden/corrections.csv`): the Philips 245P2EB is 1920x1200; two cells are not graded.

### Next on the list, after the 20-page test (VR, 2026-12-27): five products side by side
One product per category, among the 25 the agent ran. For each: (1) the fields the fixed pipeline got, (2) the fields the agent got, (3) every spec the up to 20 downloaded pages state, also those outside our field list. Saved pages only, no credits. It feeds VR's idea of key specs per category plus open columns, which comes after it. Not started.

## Check of "read all 20" on the 85 earlier products (VR, 2026-12-27)
Rule D135 was chosen on the 40 clean-test products, not on these. Saved searches, so no credits. Baseline: 159 of 276 (fresh 45) and 185 of 229 (old 40), all 6b rules, up to 5 pages with the early stop.
- **Shows:** whether the gain of D135 holds on other products, and whether "3 or more sites agree" stays right there. **Does not show:** a clean level; the 6b fixes were written from these products. No page copies (their searches carried no page text).
- **Can gain at most:** about 117 values on the fresh 45 and 44 on the old 40 are missing. Some sites refuse now that answered before, and the other way round.
- **Then:** holds (3 points or more on each set): the default stays. No gain: the 15 points were specific to the 40.
- **Guesses before the result (rule 3):** VR: over 10 points, the gain holds at about the same size. Claude: 5 to 10 points (think so): these sets already read up to 5 pages on most products, and more of their sites refuse us.
