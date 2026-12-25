# Decisions

One line per decision: what, why, status, result. IDs never change (other docs point to them). Short by VR's choice (2026-12-16); the full entries with options considered are in git history at commit `b9291d0`. New decision: add a row at the top of its phase table, same columns.

**Status:** In force, Done (a one-off step that is finished), Parked, Open, Withdrawn, Changed by or Replaced by another decision.

### Phase 6: agent version vs pipeline (2026-12-16 onward)

| ID | Date | Decision | Why | Status | Result |
|---|---|---|---|---|---|
| D110 | 2026-12-25 | The 4B makes the agent's decisions first, tried on a few of the old 40; the 8B is tried on the same ones only if it chooses badly. The 4B reads the pages in both versions. | VR, Claude's pick: works in the toy, already loaded; reading stays the same so the comparison is fair. | In force | Tests assumption #53. |
| D109 | 2026-12-25 | The real agent runs on our own loop in plain Python, not a framework. Once Phase 6 is done, rebuild the toy in LangGraph as a learning step. | VR, Claude's pick: one agent with a few tools, and the three rules (D106 to D108) are already written; VR wants to see a framework once. | In force | The LangGraph toy is after the Phase 6 verdict and changes no result. |
| D108 | 2026-12-25 | When the page with a value does not say which size (variant) it is for, hold the value and keep looking; if nothing better turns up, it goes to review with low confidence. A value for another size is never used. | VR: "keep looking at other pages"; the quote check passes such a value because it really is on the page. | In force; toy only | Toy: spec page down for good, 26.5 goes to review instead of out as the answer; spec page down once (no retry), the agent goes back and gets 29.4 in 9 steps. Needs more than 6 steps. The real check is harder: the variant can be a size, color or finish, worded many ways (D100). |
| D107 | 2026-12-25 | A page that times out is tried once more by our code after a short wait; if it fails again, the model is told and the site is skipped for that product only, not for the run. Refusals (403) are not retried. | VR, Claude's pick: a timeout often means "not right now"; left to the model, it never went back and answered from a shop page. | In force | Toy, same timeout: 26.5 (wrong, 6 steps) without the retry, 29.4 (right, 3 steps) with it. Built into the shared page step for both versions (`enrichment/steps.py`); not yet tried on a real slow site. |
| D106 | 2026-12-25 | When the agent answers without having used any tool, remind it once; if it does it again, stop and record "gave up without trying", apart from "no page found". | VR: one extra model call may save the product. Found in the toy: one wording of the rules made the 4B say it could not search. | In force | Toy: the reminder worked, 29.4 in 4 steps instead of no answer (one task). To carry into the real loop. |
| D105 | 2026-12-16 | Phase 6 done criteria set (7 items, `docs/phase6-plan.md`); the 95% coverage target is not this phase's pass mark; time box about 5 working days. | VR confirmed Claude's draft: the phase asks agent vs fixed steps, and a tie is a result. | In force | |
| D104 | 2026-12-16 | Rule 3 predictions resume in Phase 6, with all the learning rules (explain-backs, hands-on, break-it, quizzes). | VR (voice call): "predictions, learning, everything comes back"; D88 paused them for Phase 5 only. | In force | |
| D103 | 2026-12-16 | Build and tune the agent on the old 40 (Round B's 30 plus the 10 test monitors); score the fresh 45 once, at the end, for both versions. | VR: every failure in the 45 was studied (D96, D100), so tuning on them would inflate the agent's score. | In force | Furniture stays unseen until the final run. |
| D102 | 2026-12-16 | The agent and the fixed pipeline get the same tools; any new tool (for example reading a page through Tavily) goes into both. | VR (voice call): otherwise a gain mixes the new tool with the agent's choices, and the comparison can't say which helped. | In force | |

### Phase 5: validation (2026-12-15 onward)

| ID | Date | Decision | Why | Status | Result |
|---|---|---|---|---|---|
| D101 | 2026-12-16 | Phase 5 signed off. | VR: all done criteria met (runs graded, verdict per phase, calibration and review reasons, key cells settled); the 95% coverage target is not met (50%), and that gap is Phase 6's job. | Done | Fresh 45: accuracy 85%, coverage 50%; biggest loss is finding the page. |
| D100 | 2026-12-16 | Doubtful key cells settled from the brand's own pages: Aeron width 27 to 28.3 in (Size B), Barbour fit slim to regular; Leap frame stays plastic (black chair). | VR handed it to Claude; the brand page is the most trusted source. | Done | 4 of 6 unseen wrong values are the tool reading the wrong variant on the brand page (Aeron Size A, Leap aluminum option). Apparel 93% to 96% accuracy. |
| D99 | 2026-12-16 | Phase order: the agent version comes next (Phase 6), measured against the fixed pipeline on the 45 fresh products; hardening moves to Phase 7, upload page and API to Phase 8. | VR: the agent goes straight at the biggest gap (finding pages) and has the most learning value. | In force | Search budget is the open risk: 415 Tavily credits left this month; another free tier only if both versions use it. |
| D98 | 2026-12-16 | Goal reworded: a content enrichment tool for catalog, content, e-commerce and merchandising teams; end state is PIM in by API, suggestions shown next to current values, accepted content to the storefront. | VR: the goal is easier content for the PIM and storefront, not "a file in, a file out". | In force | Enrichment will become agentic (VR); measured against the fixed pipeline on the same test, the better one is the default. PIM and storefront connections are new scope, not yet in a phase. |
| D97 | 2026-12-16 | Accuracy target: at least 95% in every category, next to the 95% coverage target (D91); when they conflict, accuracy wins. | VR: wrong values are the core worry, and accuracy had no number. | In force | Fresh 45 today: 85% overall (headphones 100%, apparel 96%, monitors 92%, furniture 45%, bookshelves 35%). |
| D96 | 2026-12-16 | Score the fresh rerun of 45 products; offline runs now check "site blocked" before "page not saved". | Claude found the flaw: blocked brand sites used up the offline download tries. | Done | Fresh: 85% accuracy, 50% coverage, 6 wrong values would publish unreviewed. Old 40 redone: 96% / 69%, 2 unreviewed wrong (was 97% / 67%, 0). No category reaches 95% coverage. |
| D95 | 2026-12-16 | VR's key (made with an LLM) for 75 products converted to the tool's values by the field rules; VR picked 3 cells. | Free-text key values would cost points for wording, not for wrong values. | In force | 245 fresh values, 7 unknown, 76 converted, all valid tool values. |
| D94 | 2026-12-16 | Field lists: apparel (material, material %, fit, closure, care); furniture (frame material, width, height, depth, weight). | VR: every field must apply to every product; Claude's first drafts had five holes. | In force | 24 sample sentences read right offline. Later run: apparel 50%, furniture 20% coverage (D96). Care replaced fabric weight after weight proved hard to find (an easier field, admitted). |
| D93 | 2026-12-16 | Qwen 4B stays the page reader; 8B and Gemma 12B tested again on the 40 products. | VR asked whether a bigger model fixes values the 4B misses on pages. | In force | 4B 97% / 67%, 8B 96% / 63%, Gemma 94% / 63%; bigger ones 2 to 4 times slower. Ran with the offline flaw (D96), not rerun. |
| D92 | 2026-12-16 | Build all 16 Round B fixes, each with an on/off switch; check offline on saved pages; one fresh rerun. | VR: 495 search credits left, so no rerun per fix. | Done | Built and checked offline (that check had the D96 flaw); fresh rerun scored in D96. |
| D91 | 2026-12-16 | Coverage target 95% in every category; accepting less is a human call after the run, not a tool rule. | VR: electronics publish specs everywhere, so low coverage there is a pipeline problem. | In force | Round B 57% overall; fresh rerun 50% (D96). Claude: one page per product will not reach 95%. |
| D90 | 2026-12-16 | Round B: filter search results by brand and identity words, score each page's match, pick by score x source trust. | VR, from Round A: 13 of 30 lost at the code filter, 4 wrong products. | In force | Built (`enrichment/matching.py`) and run: 57% coverage overall (D91). Plan cut from 22 items to 8. |
| D89 | 2026-12-16 | The 30 new products get full seller-style titles; Round A on short titles kept as the baseline. | VR: catalog teams receive long seller titles, not short names. | In force | Titles written by Claude from memory. Long titles carry some answers, as real ones do. |
| D88 | 2026-12-16 | No predictions this phase; run Round A on all 40, then tune on the 30 new products only. | VR: Phase 5 is to find out whether it works, and tune until it does. | In force | Round A run. Claude checks its own grading against the monitors' key (#48). |
| D87 | 2026-12-16 | Claude grades the 30 non-monitor products against saved pages; VR does no hand checking; monitors use the key. | VR: hours of hand review had already gone in. | Changed: VR's keys used instead | Risk noted: the grader also built the pipeline (#48). The old 30 were then graded against VR's 30-product key, the fresh 45 against VR's 75-product key (made with an LLM, D95). |
| D86 | 2026-12-16 | Add 10 golden test monitors as a control (40 products, 4 categories), drawn at random from 52. | VR wanted monitors in; Claude: if monitors fail too, the runner broke. | In force | Runner change built and run; the 10 are in every 40-product run (D93, D96). |
| D85 | 2026-12-16 | Keep download order (brand site, spec pages and PDFs, the rest); retailers-second decided after Round A. | VR expects big retailers to block too; one product is too little evidence. | In force | The "wrong battery" was an extraction error (reads first number), not a bad source; "pick the largest" added in D90. |
| D84 | 2026-12-16 | Local commits allowed again; no GitHub push until Phase 5 ends unless VR says yes. | VR. | In force | - |
| D83 | 2026-12-16 | Round A downloads 3 other pages, then up to 20, and logs where the usable page came from. | VR; 4b numbers included the cap-20 stage, so cap 3 alone would be unfair. | Changed by D90 | H1: usable page at position 1, within 3. |
| D82 | 2026-12-16 | Search asks for 20 results (same 1 credit); brand site found by its name in the web address, no typed list. | VR's design, after Claude's miss: Sony was not in the typed brand list. | In force | H1 (Sony): all 7 Sony sites blocked (403); a spec site used instead. |
| D81 | 2026-12-15 | Each of the 20 Phase 0 to 4b review findings gets a home: fixed, Phase 5, later, or open. | So no finding is lost. | In force | 20 findings placed; F20 (data backup) open with VR. |
| D80 | 2026-12-15 | Tool is for non-technical catalog teams, any category, up to about 100,000 products, in batches. | VR: "product" can mean very different sizes. | In force | Very large scale out of scope; free search covers tests only. |
| D79 | 2026-12-15 | Phase 5 becomes validation: 30 real products in 3 other categories; later phases move by one. | VR: only real products show whether two weeks of work is useful. | In force | Changes part of D49. Plan in `docs/phase5-plan.md`. |

### Phase 4 (2026-12-13 onward)

| ID | Date | Decision | Why | Status | Result |
|---|---|---|---|---|---|
| D78 | 2026-12-15 | Review fixes: confidence caps follow the value; brand never capped; a reason column per field; headline scores leave brand out. | Bugs found in the Phase 0 to 4b review (Claude); VR said go. | In force | 240 tests pass. Test headline without brand: accuracy 94.4% to 93.6%. Not measured on dev. |
| D77 | 2026-12-15 | Accept 4b's per-field miss on dev (color 4.1%, refresh rate 3.5%, cap 3%); break-it check before sign-off. | VR: test already scored; fixing now would tune with test in view. | Done | Overall dev wrong values 1.4% met the 1.5% cap. |
| D76 | 2026-12-15 | Four field fixes: bare "Diagonal 21.5" read as inches when safe, Ultrawide 4K, other refresh rates mean "low", two colors partial. | Claude's rules, handed over by VR; leftover cleanup before closing 4b. | In force | Accuracy 97.5% to 97.4%; high-level accuracy 99.1% to 99.4%; review 67 to 69. |
| D75 | 2026-12-15 | Answer-key port entries with count 0 ("DVI: 0") are not scored. | VR, Claude's pick: the tool never writes 0, so they were always misses. | In force | Coverage up about half a point on every run; accuracy unchanged. |
| D74 | 2026-12-15 | Held page allowed as a low-confidence last resort; reviews, blogs, forums, search-results pages rejected; .co.uk bug fixed. | VR; a review page gave a wrong product. Claude found the .co.uk bug. | In force | Dev accuracy 97.1% to 97.5%, coverage 66.2% to 64.4% (both a tie); usable products 102 to 97. |
| D73 | 2026-12-15 | Every web search names brand, model code and the product type word (from category settings). | VR: a search without "monitor" found a Liverpool postcode page; Claude's design miss. | In force | One-product test: postcode pages gone, but still no usable page. |
| D72 | 2026-12-15 | A short "verify you are human" page counts as a block; its site is skipped for the run. | VR, Claude's pick: these were mislabelled "not our product". | In force | 28 pages relabelled; usable products unchanged (102). |
| D71 | 2026-12-15 | No rule for pages matched only on a shared family code (known risk); every Icecat site off-limits. | VR declined Claude's rule: it would be fitted to one example. | In force | Wider rules would cost 25 to 40 products; no number changes. |
| D70 | 2026-12-15 | Dev run with 4b pages: library page first, else best 4b page; values from non-manufacturer pages capped at medium. | Claude's calls, handed over by VR during a break; VR kept all five later. | In force | Dev accuracy 98.4% to 97.1%, coverage 48.5% to 66.2%, wrong values 0.7% to 1.7%. |
| D69 | 2026-12-15 | Code match allows dots in page heads; clearer "needs browser" label; a second, looser search; browser parked. | Claude found the dot bug on saved pages; assumption #35 broke. | In force | Usable products 82 to 84 of 129; loose search test found 0 new pages. |
| D68 | 2026-12-15 | Staged download: manufacturer pages first, else at most 3 others; stage 2 only for products left with nothing. | VR's design; downloading all 1,207 candidates would not scale. | In force | Stage 1: 76 of 128 usable, but a hand-check found 6 wrong pages; short-code rule removed them. Stage 2: 66 to 82, 0 wrong. |
| D67 | 2026-12-15 | A page showing a sibling part code or version tag is held (kept apart, not used). | VR; a page for a sibling Acer model passed the identity check. | In force | Only the Acer page moved; designed on the same pages it was tested on. |
| D66 | 2026-12-14 | Page search uses the Tavily free plan only; Firefox via Playwright for JavaScript pages. | Claude: free, no card, built for code; Brave needs a card, others scrape. | In force | Sitemaps tried first and dropped at 1.7 GB, brand 7 of 17 (Claude's miss: no one-brand test). Tavily test failed its rule (4 of 5 known, 1 wrong page). |
| D65 | 2026-12-14 | Page checks: count number-plus-unit values to decide "has specs"; Icecat-copy check on every page. | Claude: works for any category with no word list. | In force | Built and tested offline; Ernitec's own site scored 0.82 (shows Icecat's table). |
| D64 | 2026-12-14 | Page sources: manufacturer page or PDF first, then the best other source where the model is sold. | VR: many retailer pages are not Icecat copies; aim is 95 to 98% with a page. | In force | Changes D29's manufacturer-only rule. No VPN to get past blocks. |
| D63 | 2026-12-14 | Phase 4b: get all pages first, then one extraction run; no stop rule or page floor. | VR: pages are the bottleneck, and one model run beats two. | Done | Claude's caveat: manufacturer-only ceiling about 86 dev products. |
| D62 | 2026-12-14 | Screen size stays strict: 44.5 vs "45-inch" is a near miss, not right. | VR raised it, then kept the rule: rounding is a display choice. | In force | No rescoring. |
| D61 | 2026-12-14 | Dimensions sorted in code: largest is width, smallest depth, middle height. | VR; pages list dimensions in different orders, so right numbers scored wrong. | In force | Built 2026-12-15. |
| D60 | 2026-12-14 | A resolution quoted from an "up to" claim is rejected in code. | VR: a prompt rule is a request; a code check is a guarantee. | In force | Built 2026-12-15. |
| D59 | 2026-12-14 | Parked runs: 8-bit 4B closed; hosted model moved to a later phase (now Phase 7). | VR: every comparison tied; hosted needs an account and sends data out. | Done | Phase 4 criterion 7 met. |
| D58 | 2026-12-14 | Pipeline keeps Qwen3 4B Instruct, decided without waiting for Phase 4b. | VR: all four models tie; 4B is fastest and sends fewest to review. | In force | Test: 4B 93.0% vs 8B 91.0% accuracy; 63 vs 83 to review. Reconfirmed on pages (D93). |
| D57 | 2026-12-13 | Video ports count inputs only; an output like DisplayPort Out is its own type. | VR: shoppers count the sources they can plug in. | Parked | Measured first: affects 1 dev value, about 0.1 point; not worth a full prompt rerun. |
| D56 | 2026-12-13 | Add Gemma 3 12B (another model family) on 20 dev products; it never judges its own answers. | VR: separates model family from model size. | Done | Tied the 4B, more rejected values, about 2.5 times slower. |
| D55 | 2026-12-13 | LLM-as-judge (a model grading answers) on disagreements, compared with VR's hand-check. | VR: tests whether a model can stand in for a person (#27). | Done | Gemma agreed with VR on 12 of 32 (38%); #27 broke; judge not used. |
| D54 | 2026-12-13 | Try Promptfoo (an eval tool) as a toy on 10 dev products; our scorer stays the truth. | VR wanted to see how a real tool works. | Done | Built-in checks could not separate the models; our scorer plugged in could. |
| D53 | 2026-12-13 | Phase 4 done criteria: 7 items. | VR. | Done | All 7 met; Phase 4 signed off 2026-12-14. |
| D52 | 2026-12-13 | Model comparisons use prompt p4 unchanged, thinking off: one change at a time. | VR: changing model and prompt together hides the cause. | In force | 4B answers unchanged by the switch. Leans slightly toward the 4B. |
| D51 | 2026-12-13 | A gap under about 3 points is a tie; values where two models disagree are hand-checked. | VR (option c): small set and key errors make small gaps luck. | In force | - |
| D50 | 2026-12-13 | Phase 4 narrowed: Qwen3 8B and 4B Thinking first; 8-bit and hosted parked; no paid models. | VR: size most likely to matter; the thinking run is free. | Done | 8B run done; parked runs settled by D59. |

### After Phase 3 (2026-12-08 to 2026-12-09)

| ID | Date | Decision | Why | Status | Result |
|---|---|---|---|---|---|
| D49 | 2026-12-09 | Second category deferred: monitors go through Phase 4 first; category picked later. | VR: a second category now would mostly repeat Phases 0 to 3. | Changed by D79 | Also corrects D46: food was Claude's suggestion, not VR's. |
| D48 | 2026-12-08 | Keep "impact"; food golden set English only with a language check; keep `not_applicable`. | VR: the language choice decides which products enter the set. | In force | Not built; waits for a second category. |
| D47 | 2026-12-08 | Docs restructure: spec files renamed by what they answer, functional spec added, decisions numbered. | VR asked (two "spec" files were confusing); Claude picked the names. | Done | Found two gaps: non-English text, `not_applicable` never produced. |

### Phase 3: confidence and review (2026-12-07 to 2026-12-08)

| ID | Date | Decision | Why | Status | Result |
|---|---|---|---|---|---|
| D46 | 2026-12-08 | General engine: one settings file and one rules file per category. | VR: monitor knowledge was spread through the code. | In force | Replays identical before and after (400 rows). The goal behind it: any catalog team, any category (D49, D80). Phase 5 ran 5 more categories from field lists (D94). |
| D45 | 2026-12-08 | Reject a refresh rate whose quote names a different resolution (a cross-field check). | VR agreed, from a break-it test. | In force | Break-it: 2 of 3 wrong refresh rates caught; dev unchanged. |
| D44 | 2026-12-08 | One or two rejected fields alone no longer send a product to review. | VR, Claude's pick: a removed value cannot publish anything wrong. | In force | Dev review 76 to 60. To revisit with more data. |
| D43 | 2026-12-08 | Low always reviewed, 20% of medium sampled, high published. | VR: reviewing all medium sent 84 of 100 products to review. | In force | Test: 63 of 100 to review, 12 of 13 wrong values among them. |
| D42 | 2026-12-07 | Confidence levels built; scorer prints a calibration table (accuracy per level). | Claude built VR's design; fixed a port-count bug found on the way. | In force | Dev high 99.7%, medium 94.5%, low 83.3%; test 98.7%, 92.2%, 84.6%. |
| D41 | 2026-12-07 | Rules for what makes a value high, medium or low confidence. | VR, from walking through the 9 wrong dev values. | In force | Order held on test: high above medium above low. |
| D40 | 2026-12-07 | Three coarse confidence levels, not a fine score; growing the golden set parked. | VR: 9 wrong values cannot check a fine score. | In force | Levels separate on test; medium and low ranges overlap. |

### Phase 2: manufacturer pages (2026-12-06 to 2026-12-07)

| ID | Date | Decision | Why | Status | Result |
|---|---|---|---|---|---|
| D39 | 2026-12-07 | Six field rules (ports split, range top, two colors, aspect ratio, panel list, without stand); prompt p4. | VR approved the list; Claude built and measured. | In force | Dev wrong values 1.3% to 1.0%, accuracy 97.0% to 97.9%. |
| D38 | 2026-12-07 | Ports count every socket. | Claude wrote it without checking the answer key, which it contradicted. | Withdrawn | Withdrawn the same day; replaced by the ports split (D39). |
| D37 | 2026-12-07 | Wrong-product check built into the scorer, reported on every run. | VR: a tested check beats someone remembering to do it. | In force | Own page 38 of 38 on dev, 34 of 34 on test. |
| D36 | 2026-12-07 | Fuzzy search compares title with page head, threshold 0.70; how the test library was built. | Claude's calls, delegated by VR to finish Phase 2. | In force | Right suggestions: 2 of 5 dev, 2 of 11 test. Threshold is fragile. |
| D35 | 2026-12-07 | Fixes from the dev page errors: spec-sheet inch size, decimal comma, unit from quote, multi-model pages to review. | VR; an HP product got another model's values from a 4-model guide. | In force | Dev wrong values 2.4% to 1.3%, accuracy 92.2% to 97.0%. |
| D34 | 2026-12-07 | Strict tier searches all saved pages for the whole model code, not a hand-linked page. | VR, Claude's recommendation: nobody hand-links 100k products to pages. | In force | 0 wrong-product matches on dev and test. |
| D33 | 2026-12-07 | HP pages with a broken certificate chain stay "not found". | VR: a site's own setup fault is treated like a block. | In force | 4 dev products without a page. |
| D32 | 2026-12-06 | Dimensions without stand only; USB counts downstream only; anything unclear is blank and flagged. | VR, after two wrong values with real quotes in the pilot. | In force | Pilot wrong values 4.5% to 0%, coverage 77.8% to 73.3%. |
| D31 | 2026-12-06 | Strict match key is the model name, part code optional; name must be in the page title or heading. | VR: inputs often carry retailer part codes that pages do not show. | In force | Pilot 4 of 10 exact; 0 wrong-product matches later. Replaces D7. |
| D30 | 2026-12-06 | Saved pages: plain download plus PDF spec sheets; blocked pages are "not found", never bypassed. | VR, Claude's recommendation: a block is the site saying no. | In force | Pages for 52 dev and 43 test products, plus 22 sibling pages. |
| D29 | 2026-12-06 | Phase 2: manufacturer pages only, exact match first, any non-exact match goes to review. | VR: retailers copy Icecat (the answer key); wrong specs are worse than missing. | Changed by D64 | Test coverage 30.5% to 42.3%, wrong values 1.1% to 2.0%, 0 wrong products. |

### Phase 1: extraction from seller text (2026-12-01 to 2026-12-02)

| ID | Date | Decision | Why | Status | Result |
|---|---|---|---|---|---|
| D28 | 2026-12-02 | Final Phase 1 prompt is p3. | Same scores as p2; wording matches the agreed definitions. | Replaced by D39 | Test: wrong values 1.2%, accuracy 90.4%, coverage 30.5%. |
| D27 | 2026-12-02 | An Ollama (local model runner) outage stops the run instead of failing every product. | VR's break-it test: 76 products marked failed in 8 seconds. | In force | Rerun resumes; two tests replay the break. |
| D26 | 2026-12-02 | Refresh rate = highest at native resolution, no overclock; Dell key fix; DP Out counts as a port. | VR checked Dell's page; one number keeps the field scorable. | In force (ports line: D57 parked) | Ports line changed by D57 (parked, not built). Looser port counting rejected (wrong values 0.7% to 2.6%). |
| D25 | 2026-12-02 | One-call vs seven-call experiment moved to Phase 4. | VR: gain would be within noise at 7 times the model time. | Open | Phase 1 to 3 use one call; not in Phase 4's narrowed list (D50), never run. |
| D24 | 2026-12-02 | Color must name a color (code check); prompt p2. | Error analysis: only the model's share of errors is fixable by prompt. | In force | Color wrong values 3.1% to 0%; products flagged 74 to 47. p2 fixed none of the 9 wrong values. |
| D23 | 2026-12-02 | Model-code decoding (guessing size from Dell codes) dropped. | VR: per-brand rule tables do not scale and break silently. | In force | Screen size coverage 32.3% to 29.3%; wrong values unchanged. |
| D22 | 2026-12-02 | VR approved Claude's five build-time calls; unknown brand noted, not flagged. | Brand is copied from input; nothing to check it against yet. | In force | - |
| D21 | 2026-12-02 | A prompt cut off by the context limit is an error, not a quiet answer. | VR's break-it: a cut prompt gave invented zeros with no error. | In force | Silent failure made loud; context stays 8,192 tokens. |
| D20 | 2026-12-02 | Fixes after the first dev run; the model's raw answer is saved for replay. | Claude's calls; bugs found by reading rejected values. | In force | Replay tests a code fix in seconds, no model call. Dev score now a bit optimistic. |
| D19 | 2026-12-02 | Evidence check treats curly and straight quotes and dash types alike. | Claude's call: models swap them, so real quotes were rejected. | In force | Real quotes no longer rejected as inventions. |
| D18 | 2026-12-02 | Save each product's row as it finishes; a stopped run resumes. | VR asked for a network pause; the real Phase 1 risk was stops. | In force | A stopped run resumes without losing finished work. |
| D17 | 2026-12-02 | Phase 1 done criteria: 7 items, no target score. | A target invites tuning the prompt to the dev set. | Done | Met: test wrong values 1.2% at 30.5% coverage (VR's bar: about 2% at 30%). |
| D16 | 2026-12-02 | Phase 1 extraction design agreed (`docs/phase1-extraction-design.md`). | VR designed it; Claude found 4 holes and VR had Claude settle them. | Changed by D23 | Built as designed; decoding later dropped (D23); confidence designed in Phase 3 (D41). |
| D15 | 2026-12-01 | GitHub repo starts private; public later. | VR's call. | In force | Changes D5. Ready for public since 2026-12-08; the switch is VR's. |
| D14 | 2026-12-01 | Extraction model: Qwen3 4B Instruct, 4-bit, via Ollama. | About twice as fast as 8B; the Thinking variant cannot switch thinking off. | In force | About 7 s per product. Kept after Phase 4 (D58) and Phase 5 (D93). |
| D13 | 2026-12-01 | Run models with Ollama, not LM Studio or raw MLX. | Built for code calling models; also serves embeddings. | In force | - |

### Phase 0: setup, scope, dataset, spec (2026-11-27 to 2026-11-28)

| ID | Date | Decision | Why | Status | Result |
|---|---|---|---|---|---|
| D12 | 2026-11-28 | When sources disagree, keep the higher-trust value, log the conflict and lower its confidence. | Reviewing every conflict does not scale to 100k products. | In force | Provisional: whether the higher-trust source is right more often is not measured. |
| D11 | 2026-11-28 | Screen size scored strictly; near misses (within 0.5 inch) shown separately. | So rounding does not hide real errors. | In force | 24 for 23.8 counts as wrong. Reaffirmed by D62. |
| D10 | 2026-11-28 | Spec v2: leakage rule, made-up value (hallucination) rate as headline metric, a "rejected" status. | Two reviews both flagged leakage and separating inventions from gaps. | In force | Basis for all scoring; now `docs/requirements.md`. |
| D9 | 2026-11-28 | Golden set frozen by a committed ID list; content stays local. | Icecat changes daily; re-sampling would give different monitors. | In force | The same 200 monitors in every phase. |
| D8 | 2026-11-28 | Golden set input is a plain seller-style feed, the same for every phase. | VR: rich titles hold answers; changing input per phase breaks comparison. | In force | Phase 1 is an honest low baseline (30.5% coverage). |
| D7 | 2026-11-28 | Strict UPC/GTIN (barcode) match moved from Phase 1 to Phase 2. | Phase 1 has no reference catalog to match against. | Replaced by D31 | Matching uses model names; most input has no barcode. |
| D6 | 2026-11-28 | Category is monitors, 8 scored fields. | Every field must be scorable right or wrong against the answer key. | Changed by D46 | Icecat check passed (all 8 fields present). Engine now general. |
| D5 | 2026-11-27 | Public repo; personal notes stay local, never committed. | The build is worth sharing; git history is permanent. | Changed by D15 | Private notes never committed. |
| D4 | 2026-11-27 | Dataset is Open Icecat. | Manufacturer-supplied answers make a trustworthy key. | In force | 200-monitor golden set; the key has errors (6 of 30 hand-checked dev products). |
| D3 | 2026-11-27 | One Claude Code install (desktop app). | Same job, fewest moving parts. | In force | - |
| D2 | 2026-11-27 | Commit email is the GitHub noreply address. | Keeps the real email out of public history. | In force | Checked 2026-12-08: no personal email in history. |
| D1 | 2026-11-27 | Install tools with Homebrew. | One way to install, update and remove everything. | In force | - |
