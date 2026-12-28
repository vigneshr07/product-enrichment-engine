# Assumptions

What the project takes as true without proof, and whether it still holds. One line each; numbers never change (other docs point to them). Add a new one the moment it is made. Cost to undo: low (a setting), medium (one module or a rerun), high (the design or the golden set). The long version with full evidence is in git history at commit `b9291d0`.

| # | Assumption | Cost | Status |
|---|---|---|---|
| 1 | One category is enough; the code can be monitor-specific | high | **Broke** 2026-12-08: the goal is any category (D46). Phase 5 ran 5 more categories from field lists. |
| 2 | The field types (number, pair, choice, counts, 3D size) cover other categories | medium | **Holds** for the 5 Phase 5 categories (yes/no works as a choice). |
| 3 | Input is English text, no images | high | **Partly broke**: one Chinese manufacturer page; non-English input is not detected. |
| 4 | Most input has no barcode, so matching relies on model codes | medium | Holds; many Phase 5 titles have no code either (#43). |
| 5 | About 8 fields per category is the right size | low | Holds (Phase 5 used 5 to 7). |
| 6 | The answer key is right | high | **Partly broke**: Icecat errors found by hand. Phase 5: the 75-product key was made with an LLM; 4 cells disagree with brand pages. |
| 7 | 200 products (100 dev, 100 test) are enough to measure with | high | **Strained**: gaps under about 3 points count as a tie (D51). |
| 8 | Scoring test once per phase keeps it unbiased | medium | **Wears out**; the 45 fresh products (Phase 5) served as a new test set. |
| 9 | Icecat text made from spec fields is the only leak to exclude | high | Holds. |
| 10 | The manufacturer's page is the most trusted source | medium | **Weakened**: pages can carry another model's specs; how often the page beats the text was never measured. |
| 11 | Pages are fetched once and don't change | low | Holds for saved pages; live search breaks it. |
| 12 | A page fits in the model's context | medium | **Partly broke**: long pages; Round B reads 16,384 tokens and cuts the rest (D90). |
| 13 | One model call for all fields is as good as one per field | medium | Open: never tested. |
| 14 | At temperature 0 a prompt gives the same answer, so answers can be replayed | medium | Holds; every rule change is measured by replay. |
| 15 | A small local model (4B) is good enough | medium | **Holds**: 8B and 12B were not better (D58, D93). |
| 16 | A quote found word for word means the value is supported | high | Holds for invention; misses a real quote about the wrong product. |
| 17 | The product name is more trustworthy than the description | low | Provisional, never measured. |
| 18 | Rules drawn from the 9 dev errors generalize | medium | **Holds** on test: high 98.7%, medium 92.2%, low 84.6%. |
| 19 | One or two rejected fields don't make the rest of a product shaky | medium | Holds, not proven (small numbers). |
| 20 | A 20% sample of medium values works as a smoke alarm | low | Unproven: no reviewer verdicts yet. |
| 21 | CSV files are enough storage; no database | medium | Holds at this size; Phase 7 adds a store. |
| 22 | One machine, one product at a time | low | Holds (8 to 30 s per product). |
| 23 | The repo stays private, so working notes can live in committed docs | medium | **Broke** 2026-12-08: going public moved learning notes to private files. |
| 24 | The answer key is independent of the input text | high | Holds for Icecat and the Phase 5 keys. |
| 25 | The matching source is separate from the answer key | high | Holds for monitors. |
| 26 | Prompt p4 is fair to every model | high | Leans to the 4B Instruct (tuned on its mistakes); accepted (D52). |
| 27 | An LLM judge can stand in for a person when grading | medium | **Broke** (D55): agreed with VR on 12 of 32. |
| 28 | Coverage is limited by the model | high | **Broke**: it is limited by pages. Phase 5 again: no page is the biggest loss. |
| 29 | The input's model number is the model code | medium | **Often false**: often a part or SKU code. |
| 30 | With a page, a bigger model fills more fields | medium | **Does not hold**: all models within the tie rule. |
| 31 | Acer's timeouts mean a slow site | medium | **Broke**: a filter on non-browser clients. |
| 32 | A name variant has the same specs except maybe color | high | Partly checked: 0 real siblings in 72 library pages. |
| 33 | Dev and test fail to get pages for the same reasons | medium | Doubtful (404s: 2 dev, 20 test). |
| 34 | A non-manufacturer page that differs from Icecat is not an Icecat copy | high | To check: a copy test before such a page is used. |
| 35 | A page with HTTP 200 is the real page | low | **Broke**: bot checks return 200; fixed (D72). |
| 36 | A page naming our model code is our product | low | **Broke again** in Phase 5: a page for a different VASAGLE model went out unseen (D96). |
| 37 | Brand plus model code is a specific enough search | low | **Broke**: codes mean other things; fixed with a type word (D73). |
| 38 | A product is enriched once; a rerun is a new file | medium | To check in Phase 7 (no current value per SKU yet). |
| 39 | The input feed is a clean CSV | low | To check in Phase 7 (needs a planted bad feed). |
| 40 | Failures are rare enough to rerun by hand | low | To check in Phase 7 (no retries today). |
| 41 | Hardening leaves accuracy and coverage unchanged | medium | To check in Phase 7. |
| 42 | The web steps only need to run on the golden products | high | **Broke** (Claude's miss): Phase 5 runs them on any product. |
| 43 | A code in the title is enough to find and recognize a product | high | **Broke**: the code filter lost 13 of 30 in Round A; Round B matches brand and title words (D90). |
| 44 | A real product page shows at least 5 measurements | medium | **Broke**: a t-shirt page has 1; replaced by "2 of our fields" (D90). |
| 45 | A new category needs hand-written patterns and rules | medium | **Broke, good news**: a field list is enough (D94). |
| 46 | The brand's own site lets us download its pages | medium | **Broke**: Sony 403, Dickies and Skullcandy 429; a block is final. |
| 47 | Big retailers block our downloads | low | Partly: Amazon and Walmart pages come back empty. |
| 48 | Claude's grades are as good as a person's | medium | Open: replaced by VR's keys (the 75-product one made with an LLM); no person checked either. |
| 49 | A title already names its type, so apparel and furniture need no type word | low | Holds so far: no page of another product type was chosen. |
| 50 | A USB-C port that takes video or charges the laptop is "USB-C up" | low | Open (with D57); used only for the 10 fresh monitors' key. |
| 51 | A brand's own site has the brand's name as its site name | medium | **Doubtful**: 6 of 45 fresh brands fail it (Crate & Barrel, Argos, Beats, Grado, Safco, Alienware). |
| 52 | The Phase 5 steps (search, page matching, download, extraction, value checks) work as separate tools, called in any order | medium | Holds so far (2026-12-25): split into `enrichment/steps.py`, old 40 replay identical; not yet called in another order. |
| 53 | A small local model (4B or 8B) can choose tools and know when to stop | medium | Open (Phase 6): D58 and D93 tested reading pages, never deciding. Toy (2026-12-25): the 4B chose the right page in 2 tool calls, but with one wording of the rules it called no tool at all. |
| 54 | The 45 fresh products are still a fair test for the agent | high | **Doubtful** (Phase 6): their failures were studied one by one (D96, D100); an agent designed from them is partly tuned to them. Handled by D103 (tune on the old 40, score the 45 once). |
| 55 | 45 products are enough to tell the agent and the pipeline apart | high | Open (Phase 6): 276 values; one version's coverage alone is 50% with a 95% range of 40% to 59% (bootstrap over products); the tie line for two versions is computed on paired results once both exist. |
| 56 | When pages disagree, the brand's page is right more often than the others | medium | Open (Phase 6): D12 and D111 lean on it, never measured. Check on the old 40 once several pages are read. |
| 57 | Reading a blocked site's content through a third party's copy is acceptable under that site's and the provider's terms | high | Open (D124, 2026-12-26): allowed for testing only; not checked. A shipped tool needs the check first. |
| 58 | The agent can choose pages from a title cut to 90 characters, the site name and our label, without the search snippet | medium | **Doubtful** (2026-12-26): Claude's build choice, not put to VR. Titles mostly show which product a page is; snippets show what the page holds (Shure: the missing weight). Not tested. |
| 59 | A second look at blank fields by the same small model finds values it missed the first time | medium | **Broke** (2026-12-26, HP 734pm ports): asked again, the same answer (0 of 4); on a cut-down page 1 of 4. Not built. |
| 60 | The key for the 30 new clean-test products, made by a helper from the makers' pages, is right | medium | Open (D132, 2026-12-26): not checked by VR. A wrong key cell hits all four runs alike, so it moves the level more than the comparison. |
| 61 | What the search provider returns as page text is a copy it already held, and it is cut at about 10,000 characters | medium | Open (D131): the first from its documentation ("never fetch live"), the second seen on 40 results. Values far down a page are out of reach. |
| 62 | Sites that agree are separate opinions, once a site family (amazon.com, amazon.nl) is counted as one | medium | Mostly holds, with one weakness seen (D138; run E): of 63 values sent out by the 3-site rule 2 were wrong, both headphones on which several sites agreed (wired for a wireless model; 30 hours where the longest stated is 45). Sites can agree on a sister version or on a headline figure. Shops that copy one supplier feed still count as two. |
| 63 | A strong hosted model judges "is this our exact product, and which value to believe" better than the small local model | medium | Supported on studied products (run D, 2026-12-28): everything written went from 75% and 87% to 81% and 96%; 10 wrong made right, 7 wrong blanked, 3 right blanked, 1 right made wrong. Run E, never-seen products: everything written went from 64% and 88% to 67% and 94.8% as shipped; 73% and 84% to 73% and 97% with copies. |
| 64 | The page ceiling counted on 2026-12-27 (about 83% on the clean 40, about 90% with copies) is close to right | high | Does not carry over to new products: on run E even a perfect review would reach 69% as shipped, 80% with copies. Was: counted from 40 products, leans high. The route's estimates rest on it. |
| 65 | A saved copy counts as a site in the agreement count, like a page we downloaded | medium | Supported (2026-12-28): the 3-site rule was checked on the 85 with no copies at all. In run D 142 of 349 pages were copies and 89 of 90 values out were right, but that is one set of studied products. Supported by run E, never-seen products: out with copies 88 of 89 right, without 76 of 79. |
| 66 | A judge's value that our code cannot re-read from its quote is right often enough to be worth a person's look | medium | Open (D156, 2026-12-28): by eye 7 of 9 in run D. Run E: 3 of 3 graded right (2 more could not be graded). Too few to settle it. |
| 67 | The answer key and the tool do not share misreadings | medium | Open (2026-12-28): both are Claude models reading web pages (the key by another model than the judge). If both misread a page the same way they agree and nobody sees it. VR's hand check of the values that went out is the guard (D159). Run E: VR completed the key and a fresh reviewer rechecked the grading; the sheet does not show which cells VR opened a page for. |
| 68 | Products whose pages a model can read are like the products of a real catalog | low | Open (2026-12-28): all five helpers said big shops refused them, so their picks lean towards readable shops. Reason for D161: VR picks the never-seen products. Run E on VR's picks: 11 of 40 had no usable page, against 3 on the clean 40. So sets picked by a page-reading model look easier than they should. |
| 69 | Grading only the values the maker's page states gives a fair picture of the tool | medium | Open (VR, 2026-12-28): run E's key comes from ONE page a product (the maker's own); the tool reads up to 20 pages. A key cell marked "unknown" is not graded, so a value the tool found on other sites is neither credit nor error there: coverage may be understated, and a wrong value goes unseen. Guard: the report counts values that went out in ungraded cells (1 as shipped on the provisional key); at the rescore, count every filled ungraded cell and spot-check those that went out. Done: 23 ungraded, 10 filled, 1 out, and its quote supports it. |
| 70 | A catalog team can often give the tool what the supplier sent them (a spec sheet, a PDF, a saved page) for products whose sites refuse us | medium | Open (VR, 2026-12-28): "It depends. It can be both": sometimes supplier files, sometimes the open web. Not pursued (D167): VR does not want pages fetched by hand for the tool. A supplier's bulk feed would be another matter, for Phase 8 if it comes up. |
