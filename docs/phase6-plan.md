# Phase 6 plan: agent version vs the fixed pipeline (D99)

## Question
Does a model that decides each product's searches and pages beat the fixed Phase 5 steps, on the same products, tools and grader? A tie is a result. The 95% coverage target (D91) stays the project goal, not this phase's pass mark.

## What limits the numbers today (rule 10, measured 2026-12-16 on the saved fresh run, 0 credits)
- The fresh 45 lost 139 values: no page 51, page found but blank 36, rejected 27, wrong 25.
- 11 products had no page: 6 had the right page in the results on a site that refused our download (Sunspel, Crate & Barrel, West Elm, Pottery Barn, Safco, Argos); 4 had only empty or low-scoring shop pages; 1 had no result past the brand filter. Better searches alone reach at most 5 of 11.
- 4 of the 6 wrong values out unseen are the wrong variant on the right brand page (D100).
- One version's coverage alone: 50%, 95% range 40% to 59% (bootstrap over products). The tie line is computed on paired results.

## Experiment design
- Same tools for both versions (D102). Tune on the old 40 (Round B's 30 plus the 10 test monitors), score the fresh 45 once (D103). Predictions before the dev and final runs (D104).

## Done when (VR, 2026-12-16)
1. **Tools:** the Phase 5 steps (search, page matching, download, extraction, value checks) work as separate tools, each with a test (#52). Any new tool (for example reading a page through Tavily) goes into both versions and is tested on one product first.
2. **Agent loop:** runs on its own with a step limit and a credit limit per product; every tool call is saved, so a run replays for free.
3. **Dev:** both versions run on the old 40; the agent is tuned only there.
4. **Final:** both run once on the fresh 45, same grader, full standard report (accuracy, coverage, calibration per level and category, review by reason, wrong out unseen), plus cost per product (credits, model calls, seconds).
5. **Verdict:** better, worse or tie, with the paired bootstrap range. Accuracy wins over coverage (D97). The better one becomes the default (D98); logged as a decision.
6. **Learning:** toy loop in plain Python first; explain-backs on the loop and the tool design; at least one break-it (tool error, blocked site, an agent that never stops); predictions before the dev and final runs; the Phase 6 story.
7. **Budget:** within the Tavily credits left this month (415 at the start); stop and ask before any run that would pass its planned credits.

Time box: about 5 working days. If it runs over, cut the dev tuning, not the final scored run.

## Fundamentals (rule 6)
Read before building (about 1 hour):
1. Anthropic, "Building effective agents" (December 2024). Workflows (code picks the steps) vs agents (the model picks them), and when an agent is worth its cost. Our pipeline is a workflow.
2. Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models" (2022, arXiv 2210.03629). Abstract, figure 1 and section 2 only: think, act, observe, repeat.
3. Ollama, "Tool support" blog post (2024) and the tool-calling part of its chat API docs. How a local model asks for a tool, and how the result goes back.
4. Optional: Lilian Weng, "LLM Powered Autonomous Agents" (2023): planning, memory, tools.

Toy (plain Python and Ollama, no project code, no credits), `toys/agent_toy.py`:
- Two fake tools over a made-up catalog of 4 pages: `search(query)` and `read_page(url)`. One page is blocked, one is a listing page, one is the right brand page with sizes A, B and C, one is a shop page.
- Task: "Find the width of the Aeron chair, Size B." The loop sends the task and the tool list to the 4B model, runs whatever tool it asks for, sends the result back, and repeats until it answers or hits 6 steps.
- Watch: does it pick tools sensibly, recover from the blocked page, read Size B and not A, and stop?
- Break-it: a tool that raises an error; a step limit of 2; a made-up tool name.

## When two pages disagree (D111, VR 2026-12-25)
1. **Same product?** The model number and part number must match. A page for another variant is dropped, not counted as a disagreement.
2. **Really different?** Convert units first, then compare by field type:
   - measured sizes (width, weight, battery life): the same if within 1 to 2%;
   - exact specs (refresh rate, resolution, number of shelves): must match exactly;
   - text (material, color): same meaning.
3. **The brand's page wins.** If other sites disagree, its value goes in, marked as disputed, with lower confidence, and is flagged for review.
4. **No brand page, and the others disagree:** keep looking, up to 5 pages opened per product in total (pages, not searches; the fixed pipeline also opens 5 per search). Then the value goes in, flagged for review.

Gaps Claude filled, VR can change them:
- **No model number** (30 of the 45 fresh products have none): the title's checklist decides instead (D113). D108 still holds a value whose page names no size.
- **Two pages of the brand disagree:** the page that matches our product best wins, flagged for review. Real case: IKEA KALLAX Shelf Unit, 4x2 Cubes, White, 77x147 cm. One IKEA page gives width 146.5 and height 76.5 (lying down), four give 76.5 and 146.5 (standing).
- **Which value goes in for rule 4:** the one from the page with the highest match score x source trust, as the pipeline does today.

Start the size tolerance at 1%, or 0.5 for small numbers (the grader's own line), and tune it on the old 40. Not covered yet: box size read as product size.

Built 2026-12-25 in `enrichment/combine.py`; the fixed pipeline can use it too (`round_b.py --read all`, off by default). "Surely our product" is the title's checklist in `enrichment/fingerprint.py` (D113). If no page is surely ours, even the brand's page does not settle a disagreement.

### Measured: the fixed pipeline reads every usable page (old 40, 2026-12-25, 0 credits, 25 extra model calls)

| | Best page only | Every usable page |
|---|---|---|
| Accuracy | 95.8% (158/165) | 95.2% (160/168) |
| Coverage | 69.0% (158/229) | 69.9% (160/229) |
| Wrong out unseen | 2 | 1 |
| Products to review | 29 | 31 |

- **Coverage barely moves (3 blanks filled, 2 right).** Of the 61 blanks left, 39 are on products with one usable page or none, so there was nothing more to read. On the other products the extra pages mostly lack the same fields.
- **It catches wrong values.** VASAGLE bookcase (B7): width 30 and depth 33.8, both wrong, went out unseen; another page said 60 and 30, so it now goes to review.
- **New wrong value, unseen:** beyerdynamic DT 770 Pro (H7), 345 g from a shop page, the only page with a weight; the key has 270 g without the cable.
- So more coverage needs new pages, which means new searches. That is what the agent can do and the fixed pipeline can't. By D102 both versions read every usable page in the comparison.

## The agent loop (built 2026-12-25, `enrichment/agent.py`, D115)
- **Start:** the model gets the title, what is blank, and the results of our standard first search as a numbered list.
- **Each step it picks one:** open a result, search again in its own words, or stop. Our code runs it and answers in a few lines: what the page gave, what is blank or in doubt, how many pages and searches are left. Never the page text.
- **It never writes a value.** Values come from the reader with quotes, and are combined by D111 to D113.
- **Stops:** the model says so (one nudge if something is missing), 5 pages, 3 searches, or 12 steps. Never using a tool is logged apart ("gave up without trying").
- **Saved:** every decision, search, page and step, so a run replays with no credits and no model calls.
- **Run it:** `round_b.py --agent` (same runner, output and scorers as the fixed pipeline).
- **First try, saved pages only:** VASAGLE bookcase (B7) got 60 x 30 cm, which the fixed pipeline gets wrong; IKEA KALLAX (B2) ended on the right size after a nudge. Two products, so no proof.

### First live run: 8 of the old 40 (2026-12-25, 6 credits)

| | Agent | Fixed pipeline, same saved pages |
|---|---|---|
| Right, of 45 | 32 | 30 |
| Wrong | 2 | 0 |
| Blank | 11 | 15 |

- The fixed pipeline had 29 in the earlier replay; one of its pages had never been downloaded. With the agent's downloads available it gets 30, so 30 is the fair number.
- **One search paid off:** Philips 229C4QHSW, angle "source", found the maker's datasheet (screen size and dimensions). The other 5 searches (4 blank fact, 1 source) filled nothing.
- **Both wrong values are on that monitor:** HDMI 2 was read from a customer's review on the maker's page; "white" was right: Philips' spec page says so (checked by VR), and the answer key is corrected. **With the corrected key: agent 33 right, 1 wrong; fixed pipeline still 30 and 0.**
- **It passed over the best page:** Samsung M70F, results 1 and 2 carried our exact model number; it opened the US pages of another version first and lost the color.
- **Few pages left after a search:** 3 or 4 of the 5 were already used before the first new search on 4 of the 5 products that searched.
- Eight products can't show which version is better.

### Rerun of the same 8 with D117 and D118 (2026-12-25, 8 credits)

| | Agent, first run | Agent, rerun | Fixed pipeline, same saved pages |
|---|---|---|---|
| Right, of 45 | 33 | 32 | 30 |
| Wrong | 1 | 1 | 0 |
| Blank | 11 | 12 | 15 |

(Corrected key, all three.) One value apart is a tie: the two changes did not help.
- **None of the 8 new searches filled a blank**, though good pages were in the lists. The 4B chose badly: for the Bose QuietComfort Ultra it took a Facebook post and the 2nd generation's page, not Bose's own specifications page for our model (result 25); for the Samsung M70F it passed marked pages over 3 times.
- **So the decider is the limit now**, not when it searches. Next: the 8B decides (D110's fallback), the 4B keeps reading.
- Some blanks can't be won by choosing better: sony.ca, officesupply.com and sauder.com refuse us or return nothing.

### The 8B decides, the 4B reads: same 8 products (2026-12-25, 5 credits, `--decider`)

| | 4B decides (rerun) | 8B decides | Fixed pipeline, same saved pages |
|---|---|---|---|
| Right, of 45 | 32 | 37 | 30 |
| Wrong | 1 | 2 | 0 |
| Blank | 12 | 6 | 15 |
| Opened pages that were usable | 11 of 31 | 17 of 28 | |

- **The 8B seems to pick better pages:** 61% usable, against 35% in the 4B's rerun and 50% (14 of 28) in its first run. A hint, not proof, on 8 products.
- **3 of its 5 extra right values are luck:** the Fruit of the Loom Valueweight's material, fit and sleeve come from another product's page (a US undershirt 3-pack), which happens to have the same specs. Without them: 34.
- **A hole in our rules:** a page that is not surely our product may fill a blank at medium confidence, so it could go out unseen. Closed by D120: kept, low, always reviewed. Replayed on these 8: same 37 values, with the three lucky ones and the Bose weight now low.
- **Second wrong value:** Bose weight 250 g from a shop, key 254 (1.6% off, just outside our 1%).
- Thinking off for the 8B, as for the 4B. About 2 seconds per decision; both models nearly fill the Mac's memory, so products run one at a time.

### All of the old 40, 8B deciding (2026-12-25)
- **To win:** 168 or more of 229 values right (fixed pipeline: 161; gaps under 3 points are a tie, D51).
- **End goal, set by VR, not expected from this run:** coverage of 90 to 95%.

| Of 229 key values | Agent (8B decides) | Fixed pipeline, same saved pages |
|---|---|---|
| Right (coverage) | 160 (69.9%) | 161 (70.3%) |
| Accuracy of filled values | 160 of 169 (95%) | 161 of 169 (95%) |
| Products to review / wrong values out unseen | 29 / 0 | 32 / 1 |
| New credits | 46 (51 new searches) | 0 |

- **A tie.** 148 values are right in both, 12 only with the agent, 13 only with the fixed pipeline; the better of the two each time would be 173 (75.5%).
- **New searches rarely pay:** they gave new facts on 6 products. 16 of the 66 pages opened from them were usable.
- **Wasted steps:** 69 of the agent's opens went to sites already known to refuse us (free in pages, not in steps); 5 products ran out of steps.
- **Why the agent's 60 empty values are empty** (approximate, by script): 18 a usable page had the field but our checks threw the reader's value away; 26 no usable page (12 mostly refused or empty, 14 not our product); 9 the page doesn't say; 7 the reader seems to have missed it. For the fixed pipeline the first group is 32 of 60.
- **At least 8 of the values our checks threw away were right** (read by hand): sizes "ohne Standfuß" and "senza base" (without stand), "2DP", "Noise control None", ports in a Japanese table. The checks know English wording only. Shared by both versions, so it lifts both.
- **So page choice is not the main limit.** Bottleneck now: our own checks on non-English and unusual wording.

### The checks fixed (D121, 2026-12-25)
- **How it was tested so far:** the saved reader answers of the old 40's 108 usable pages went through the checks before and after. 22 values appear or grow; none disappears or changes to something else. They sit on 5 monitors and 1 pair of headphones.
- **Not fixed on purpose:** "HDMI" with no number (D26), "ribbed collar" as crew (a V-neck can be ribbed), "roomier fit" where the reader said regular.
- **Beware:** the rules were written from these 40 products, so the gain here will look better than on new ones.

### Why an exact page is not enough (old 40, runs from before D121, 2026-12-25)
- **"Exact" is our own test (D113):** the page shows our model number or barcode, or at least 80% of the title's product words with nothing against it. Any site can pass; lists, articles and comparison pages can't. The agent has one for 31 of 40 products (fixed pipeline 33): 17 on the brand's own site, 9 on Amazon only, 3 in other shops only, 2 as the brand's spec sheet on another site.
- **On those 31 the agent has 140 of 178 values right (79%).** The other 38, read by hand on the saved pages:

| Cause | Values |
|---|---|
| The page doesn't say it (weight, color, neckline, size without stand) | 9 |
| The page never mentions noise cancelling; the right answer is "no" | 4 |
| The page is unclear (which USB port it means) | 2 |
| The page names the port without a number ("Earphone Jack: Yes") | 5 |
| The page says it plainly and we lost it | 10 (5 fixed by D121) |
| The page gives another value: rounded, another version, a customer's review | 8 |

- **Two faults of ours found on the way:** the rule "never mentioned means no" is blocked by any stray "Yes" or "No" on the page (cookie banners, "Detachable: Yes") and by the 0.8 match score; and Gildan's youth, women's and long-sleeve pages passed as our G5000, which gave two wrong values.

### What combining pages adds (agent's old-40 run, before D121, 2026-12-25)
- 18 products had two or more usable pages (108 key values). Right values: first usable page alone 64, best single page 78, all pages together 83.
- On the 19 products with a usable brand page (113 key values): best brand page alone 77, all pages together 85.
- **The agent often stays on one site:** five ASUS pages gave the same 9 values as the first one; four Nike pages gave no more than the best one. Only 10 of the 18 had pages from two different companies' sites, and there combining added 2 values over the best page. Too few to say whether mixing sources helps.
- **Idea from VR, not decided:** aim for one brand page, one big shop, one other shop and one spec sheet per product.

### Replay of the old 40 with D121 and D122 (2026-12-25, saved pages, no credits)

| Of 229 key values | Fixed, before | Fixed, now | Agent, before | Agent, now (same pages) |
|---|---|---|---|---|
| Right (coverage) | 161 (70.3%) | 179 (78.2%) | 160 (69.9%) | 173 (75.5%) |
| Accuracy of filled values | 161 of 169 (95%) | 179 of 187 (96%) | 160 of 169 (95%) | 173 of 181 (96%) |
| Products to review / wrong values out unseen | 32 / 1 | 31 / 1 | 29 / 0 | 29 / 0 |

- **Still a tie:** 6 values apart, 2.6 points (D51: under 3 is a tie). Right in both 162, only fixed 17, only agent 11.
- **No right value lost and no new wrong one** in either version. 14 of the fixed pipeline's 18 gains are on monitors, 4 on headphones, none on T-shirts or bookcases.
- **How the agent was replayed:** its opened pages, read and combined with the new checks (`validation/replay_agent_pages.py`; with the new rules off it gives the original 160 exactly). It made no new decisions, so hiding refusing sites is not tested here.
- **The rules were written from these 40 products,** so expect a smaller gain on new ones.
- **The fixed pipeline's 42 remaining blanks** (by script, approximate): 20 our checks rejected the reader's value (several rightly: "ribbed collar", garbled quotes), 11 not on the page, 9 no usable page, 2 missed by the reader.
- **Left over:** a sister product's page can still overwrite what the seller's title says (Gildan: title "Short Sleeve", page "long"), low and reviewed.

### Final run: the fresh 45, once (2026-12-25 and 26, tags `fresh6fixed` and `fresh6agent`)

Per category (values, confidence, review, pages, causes of the missing values): `docs/phase6-results.md`.

| Of 276 key values | Phase 5 | Fixed pipeline now | Agent (8B decides) |
|---|---|---|---|
| Right (coverage) | 138 (50%) | 144 (52%) | 150 (54%) |
| Accuracy of filled values | 138 of 162 (85%) | 144 of 172 (84%) | 150 of 175 (86%) |
| Products to review / wrong values out unseen | 26 / 6 | 25 / 4 | 28 / 2 |
| High / medium / low values that are right | 91% / 82% / 93% | 92% / 83% / 71% | 94% / 87% / 68% |
| Credits if nothing had been saved, all 45 | 80 | 80 | about 132 |
| Seconds per product | | about 29 | about 64 |

| Coverage | Monitors | Headphones | Bookcases | Clothing | Furniture |
|---|---|---|---|---|---|
| Phase 5 | 62% | 78% | 12% | 52% | 20% |
| Fixed pipeline now | 57% | 85% | 12% | 68% | 20% |
| Agent | 61% | 83% | 12% | 72% | 24% |

- **By our rule a tie:** the agent is 6 values ahead, 2.2 points (D51: under 3 is a tie). Paired bootstrap over products, 95% range: coverage -1.0 to +5.4 points, accuracy -1.8 to +6.3. Same number right on 34 products, agent ahead on 8, fixed pipeline on 3. The verdict is VR's.
- **D121 and D122 helped much less here:** the fixed pipeline gained 18 values on the old 40, 6 on these (range -2.3 to +7.9 points, so maybe nothing). The rules were written from the old 40. It also reads every usable page now, so the 6 is not from the rules alone.
- **Finding a usable page is the limit.** Agent: 144 of 216 right (67%) on the 33 products with a usable page, 6 of 60 on the 12 without; 8 of those 12 are bookcases.
- **The agent's own searches rarely pay:** 69 searches, 81 pages opened from them, 24 usable, 10 with a new fact, on 8 products.
- **Did our loop push it to search (VR's question)? Partly.** 30 of its 77 search requests came right after our rule D118 ordered one, 47 were its own choice (8 of the 77 were not counted as new searches). 4 pages with new facts followed the first kind, 6 the second.
- **Agent only where the fixed pipeline has no usable page:** 11 products, 62 values; agent 8 right, fixed pipeline 7, for 18 credits. Its other 5 extra values are on products where the fixed pipeline had a page.
- **Reading more pages can lose values:** monitors fell from 65 right to 60 in the fixed pipeline. Dell P2425H: ports from another page left out all the USB ports that Phase 5 had right.
- **Values checked by hand:** 12 where both versions agree with the key; 11 are backed by their quote. One is right by luck: Skullcandy (NH10), fixed pipeline, noise cancelling "no" from the quote "no data".
- **Some "wrong" values are arguable, key left as it was:** HP OMEN 32 (NM7) has two USB-C ports, the key counts one as upstream; Herman Miller Aeron and Steelcase Leap frames are part metal, part plastic; John Lewis Calia (NB4), the page and the key give different sizes, maybe two versions. Too few to turn the tie into a win for either side by themselves.
- **Did the fixed pipeline lean on the agent's searches? No (VR's question).** It spent 0 new credits because its own searches were saved in Phase 5. All 57 usable pages it read were found by those searches; none came only from the agent's.
- **Real cost, from the logs:** both start with the same first search (64 credits, including 12 lookups of a brand's own site). The fixed pipeline adds its second search for products without a page (16): 80, or 1.8 per product. The agent adds its own searches (68): about 132, or 2.9. So the agent costs about 1.2 credits more per product.
- **How it ran:** stopped once after 7 products on a download cut half way; fixed (one retry, then a failed page) and resumed. The run cost 68 credits, not 50 to 60; VR approved the extra. About 282 left in December.

## After the verdict (D109, VR 2026-12-25)
Rebuild the toy agent in LangGraph (a framework for agent loops), same task and break-its, and compare with our own loop: lines of code, what it gives for free (saving, replay), what it hides. Learning only; it does not change the Phase 6 result.
