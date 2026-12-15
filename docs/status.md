# Status

**Current phase:** Phase 4b (page coverage) on monitors, started 2026-12-14 (page search; see the evening handoff note). Plan drafted in `docs/phase4b-plan.md` (VR to review); design list below. Second category still deferred (D49).

**Phase 4b test scored once 2026-12-15:** accuracy 94.4%, coverage 61.9% (Phase 4: 93.0%, 41.4%); results in `docs/phase4b-results.md` (draft, 2 done criteria open).

**Phase 4b update 2026-12-15 (late):** pages for 98 of 129 products that had none (D68 to D70); dev run with them: accuracy 97.1%, coverage 66.2% (baseline 98.4%, 48.5%). Test not scored yet. Next: VR reviews D70, then the open rules, D57, test once.

**Phase 4** (model benchmark) **signed off by VR 2026-12-14**. All 7 done criteria met (D53); results in `docs/phase4-results.md`. Four models tie (D51); the Qwen3 4B Instruct stays (D58), confirmed on test (8B 91.0% vs 4B 93.0% accuracy, 83 vs 63 to review). Coverage is capped by manufacturer pages, not the model (#28 broke, #30 does not hold). Promptfoo toy done (D54); Gemma judge agreed with VR on 12 of 32, not used (D55). 8-bit closed, hosted model moved to Phase 6 (D59).

**Phase 3** (confidence scoring and calibration) **signed off by VR 2026-12-08**. All 6 done criteria met; results in `docs/phase3-results.md`. Test (scored once, prompt p4): high 98.7%, medium 92.2%, low 84.6% right, order holds; hallucination 1.2% (Phase 2: 2.0%), accuracy 93.0%, coverage 41.3%; review 63 of 100, 12 of 13 wrong values in review. Pushed to GitHub after sign-off. **Next:** Phase 4 (D49).

**Spec docs done (2026-12-08):** `docs/functional-spec.md` (users and use cases, behavior in each situation, constraints, impact areas, requirements vs what is built). `spec.md` renamed to `docs/requirements.md`, `extraction-spec.md` to `docs/phase1-extraction-design.md` (history). Decisions numbered D1 to D47 with an index (type, impact, status, result). Phase 1 write-up has a summary opening. README has a Stack section and a docs map.

**Open questions on the spec docs: answered by VR 2026-12-08 (D48).** Keep "impact", no undo-cost column, no label skim, no Phase 0 write-up. Food golden set English only, with a language check that skips other rows. Keep `not_applicable` for food. The spec docs were pushed 2026-12-08 (344dcbe).

**Size of what is left (estimate 2026-12-09, from measured pace):** Phases 0 to 3 took 7 working days, about 35 to 45 hours (about 10 per phase, from git commit times). Estimate: Phase 4 12 to 18 hours (about 25 if every model comparison on the list is run; pick 3 or 4), Phase 5 12 to 18, Phase 6 15 to 20, Phase 7 15 to 20. Total about 55 to 75 hours, 10 to 12 working days. A second category before Phase 6 (D49) adds about 10 to 15. Plan (VR, 2026-12-09): Phases 4 to 7 back to back; other learning runs separately and is tracked outside this repo.

**Parked for VR (explain-back, asked 2026-12-08):** if the "Full HD" mapping in `enrichment/categories/monitors/settings.toml` changes, what else moves, and why?

**Food kickoff (2026-12-08 to 2026-12-09):** assumptions check given (new #24, #25), then VR deferred the second category (D49). Fundamentals block and toys (barcode check digit, list scoring, language check) are kept for when it starts.

**Phase 3 break-it (2026-12-08):**
- Sibling line pasted into a real page (prediction: a wrong value gets through): it did not. 6 local model runs on Lenovo E24q-20 and Philips 27M1N3500LS, a sibling's "1920 x 1080 at 144/240 Hz" line in the middle or at the top, with or without the sibling's model name: the model kept the real values every time (high, published, right). Both pages state the real values 2 to 9 times, so one stray line loses. Not yet tried: a page that states the value only once (the MSI datasheet case, caught by the aspect-ratio guard). Script: scratchpad only, not kept.
- Harder case, pages that state the value once (Dell U2717D "Maximum resolution QHD 2560 x 1440 @ 60Hz"; Lenovo E24q-20 "Resolution 2560 x 1440", "Refresh Rate 75Hz"), with a sibling row in the same format and the same 16:9 shape ("FHD 1920 x 1080 @ 144Hz") right before or after: **3 of 4 runs got a wrong value through.** Dell before and after: refresh 144 (truth 60), high, published. Lenovo after: refresh 144 (truth 75), high, published. Lenovo before: resolution 1920x1080, but the seller text disagreed, so conflict, medium, and review (caught by the rejected-plus-medium rule). Resolution held in 3 of 4; refresh fell in 3 of 4, likely because the prompt asks for the highest refresh rate. The aspect-ratio guard can't help (same shape). Candidate fixes for VR to decide: (a) cross-field check, the refresh quote names a resolution that is not the chosen one ("1920 x 1080 @ 144Hz" vs 2560x1440); (b) a page stating two different values for one field lowers the level or sends to review. Script: scratchpad only.
- Fix built (decisions 2026-12-08, cross-field check): Dell before and after now caught; Lenovo after still gets through ("Refresh Rate 144Hz" names no resolution). Dev unchanged.
- One rejected field plus all high (prediction: it gets published): yes. 16 of the 40 published dev products have 1 or 2 rejected fields; the only wrong value among them is iiyama refresh 75 vs 60 (likely Icecat).

**Phase 3 draft signals (from VR's walk-through of the 9 wrong dev values, not final):**
- Exact page with a quote that states the value directly: candidate for high. A page is not 100%: 4 of the 9 came from the exact page.
- Page found but silent on the field, value from seller text (AOC U32G4): low.
- Seller text only: medium at best when it states a real number ("2560 x 1440", "27 inch"); low for a name or marketing word ("Full HD", "up to 4K"; both Acers, which also slipped past review).
- Screen size from seller text (marketing rounding, "45-inch" for 44.5): medium at best.
- Port count added up across several lines, or a quote that doesn't show the final count (Lenovo T24v-30): medium. Separately, extraction should add up all lines for a port type.
- Fuzzy (possible) page match: below exact.
- Page vs Icecat disagreements (iiyama 75 vs 60 Hz, ViewSonic ports) may be Icecat errors, not ours.
- Later, once there are more errors: cross-field checks; whether one failed port entry should lower the whole ports field (ViewSonic quirk).
 Phase 2 signed off by VR 2026-12-07. All 7 done criteria met; results in `docs/phase2-results.md`. Test (scored once): coverage 30.5% to 42.3%, hallucination 1.1% to 2.0%, accuracy 90.9% to 90.4%, wrong-product page matches 0. The 6 items "To do before Phase 3" are done (2026-12-07, prompt p4, dev page tier 1.0% hallucination, 97.9% accuracy, 47.2% coverage, 72 to review). Phase 3 opens with whether a rejected field should send a product to review. Phase 1 signed off 2026-12-02 (`docs/phase1-baseline.md`).

## Phase 4b design list (VR, 2026-12-14)
Built in the Phase 4b cheap part, after Phase 4 closes. Each open item is decided by VR one at a time when that field is built (rule 1); then one 4B dev rerun measures them all, and test is scored once at the end of 4b.

**Decided, to build:** D57 (ports: video inputs only; "DP out" and "HDMI out" as their own types; prompt p5; answer key for 9 products), D60 (reject a resolution quoted from "up to"), D61 (sort dimensions into width x height x depth).

**Code fixes (small, VR to confirm each):**
- Screen size: read "23.8-in" (hyphen); read Chinese units ("19 吋", "25 英寸"); iiyama "Diagonal 21.5" with the unit only in the table heading; range check, reject a monitor size over about 60 inches (8B wrote 102, cm read as inches).
- Color: reject color depth ("16.7M", "1.07 billion") as a color; find why "Raven black" was blocked although right.

**Definitions (VR to decide):**
- Resolution: "Ultrawide 4K" mapping (parked since Phase 2).
- Refresh rate: a page that states another model's rate once still gets through (12-08 break-it); fix or accept.
- Color: two-tone and multi-color products (first color or main color; "Black/Blue").
- Ports: does a mini DisplayPort count as DP (VR's hand-check says yes); Thunderbolt as DisplayPort; USB-C with no stated direction (unclear?).
- All fields: are quotes from non-English pages allowed when number and unit are clear (assumption #3)?

**Pages:** name matching (iiyama -W1, Philips 241B4LPCB, Samsung codes), Acer probe (network: ask first), then URL search and multi-model pages (the rest of 4b).

**Read first in a new session:** the newest handoff note below (2026-12-14).

## Handoff note (evening 2026-12-14, Phase 4b page search): read this first

**In one line:** Phase 4b started. Sources decided (D64), Acer probed (blocked on purpose, #31 broke), sitemaps tried and dropped, search service down to Exa vs Tavily. Next: the search test, after VR's usage limit resets. **Do not open with side questions; pick up here.**

### Done this evening
- **D64** source priority: manufacturer page or spec PDF (any country), then the best other source where the model is sold; Icecat copies out; no VPN past blocks.
- **D65** page checks built and tested (`enrichment/page_checks.py`): generic spec count (number plus unit), Icecat copy score on every page (Ernitec's own site scores 0.82).
- **Acer:** server (Akamai) drops non-browser clients, robots.txt included. acer.com is off-limits (D30); Acer products need other sources.
- **Sitemaps (D66 note):** run on 17 brands without a one-brand test. ASUS lists 14,000+ sitemap files of about 30 MB. Stopped at 1.7 GB, brand 7 of 17. Dropped. Code kept (`enrichment/sitemaps.py`) but not used; cache in `data/sitemaps/` (gitignored, 1.7 GB, delete on VR's OK).
- **Step 2 built** (`enrichment/page_verify.py`): download each candidate, check identity, specs, Icecat copy; new pages go to `data/library_4b/`, apart from the baseline.
- **Products without a usable page:** 128 (62 dev, 66 test), from the identity check, wrong pages included.
- **New working rule (CLAUDE.md rule 17, VR):** state constraints, compare options in one table (cost now and at scale, time, data, reliability, rules, setup), test ONE item with numbers before scaling, no "want me to" until VR chooses.

### Next, in order
1. **Search service: Tavily only (VR, 2026-12-15, D66).** Key in `.env` as `TAVILY_API_KEY`. Exa is the fallback only if the test fails.
2. **10-product Tavily test (plan agreed, run after VR's limit resets and VR says go):** 5 with a known right page, 5 without (Acer included). Pass = right page for at least 4 of 5 known, 0 wrong-product pages. Then the 128 products; cap 15 minutes or 300 searches.
3. Search step in the page finder (query: brand + model code, own site first, then others), then step 2 on the candidates; Firefox via Playwright for "needs browser" pages (install needs VR's OK).
4. Extraction fixes (D57, D60, D61, screen size 100-inch limit, color, Q1 to Q10), then ONE 4B dev run, then test once.

### Open, not blocking
- Revisit item rewording ("Phase 4 story" to test lessons): not answered.
- `docs/now.md` appeared untracked; not created by Claude; left alone.
- Two revisit items added 2026-12-14 (page checks explain-back, sitemap decision).

## Handoff note (end of session 2026-12-14): older

**In one line:** Phase 4 is signed off (4B Instruct stays, D58). Phase 4b starts with **pages first, then one extraction run** (D63). Nothing in 4b is built yet. The first job is VR's decision on sources (Q11, below).

### 1. Done on 2026-12-14
- Weekly review (private log). CLAUDE.md rules updated by VR: 2, 3, 11, 12, 14, 15.
- 8B on test, scored once: a tie, D58 stands. Parked runs closed (D59: 8-bit closed, hosted model to Phase 6).
- Judge (D55): Gemma 3 12B agreed with VR on 12 of 32; #27 broke. Promptfoo toy (D54) done.
- Field rules decided from the judge's reasoning: D60 ("up to" resolution rejected), D61 (dimensions sorted W x H x D), D62 (screen size stays strict). D57 note: "DP out", "HDMI out".
- `docs/phase4-results.md` written; VR's story told; **Phase 4 signed off by VR**.
- `docs/phase4b-plan.md` written by a side session and reviewed with VR; D63 changes its order (note at its top).
- Hand-check row 3 (ViewSonic USB-C) settled as unclear. Row 24 of the judge sheet (dimension order) no longer matters once D61 sorts dimensions.

### 2. Open decisions for VR, in this order (one at a time, rule 15)
1. **Q11, sources for the page search.** VR's direction (2026-12-14): manufacturer pages and spec PDFs first; if none, the most relevant source for that model, including regional sites (some models sell only in certain countries). VR's aim: a source for 95 to 98% of products. Claude's pick, to put to VR: retailer pages **in as a tagged, lower-trust source**:
   - fill medium or low only, never high;
   - manufacturer wins any conflict;
   - scored and reported separately from manufacturer values;
   - pages that copy Icecat excluded. Retailers often syndicate Icecat, our answer key, so a copied page would raise the score without the pipeline getting better (#9).
2. **VPN** (offered by VR). Claude's position, to put to VR:
   - not for 403 bot blocks (LG, Fujitsu, MSI): that is getting around a block (D30), and a VPN rarely beats bot detection anyway;
   - acceptable to discuss only for a genuine region wall that every visitor from a country sees;
   - decided case by case, when one turns up.
3. **How URL search is done:** a web search tool from the session, or VR searching by hand for some brands. Every fetch is announced first and needs VR's OK (network).
4. Then the plan's Q1 to Q10 at build time; screen size limit **100 inches, not 60** (a real 65-inch Ernitec is in the dev key).

### 3. Claude's comments on VR's 4b direction (given 2026-12-14)
- **Right:** pages first and one run (D63); a source priority (manufacturer, spec PDF, then others) is how real catalog teams work; regional manufacturer sites stay within D29 and are low risk.
- **Risky:** the VPN (above); 95 to 98% "full data" is not reachable from pages alone. Even with a page about 75% of fields fill, so manufacturer pages for all 86 reachable dev products give about 68% coverage. Products with a source and fields filled are different numbers; report both.
- **Missing, to build with any new source:**
  - an identity check on every new page, and break-it against siblings; wrong-product matches must stay 0;
  - the source stored with each value;
  - the same search method on dev and test, with test scored once at the end;
  - time: Part 2 grows if retailers come in.

### 4. Setup
- Work in the main folder, no worktree. Promptfoo's `node_modules` was copied into `toys/promptfoo/` (gitignored).
- Ollama models as in the 2026-12-13 note; one model at a time on 16 GB.
- All commits through this note are on `main` and pushed.

### 5. First in the new session
1. Read this note, `docs/phase4b-plan.md` (with the D63 note at its top), D57 to D63, assumptions #28 to #30.
2. The daily quiz was done 2026-12-14 (rule 11). The next working day's quiz takes at most 5 revisit items, oldest due first.
3. A pending question from 2026-12-14 on one revisit item (private checklist): ask VR.
4. Add assumptions #31 to #33 from the plan to `docs/assumptions.md` once VR agrees.
5. Ask Q11.

## Handoff note (end of session 2026-12-13): older

**In one line:** four models compared on dev; all tie on accuracy and hallucination and none moves coverage, because only 38 of 100 dev products get a usable manufacturer page. Model decision on hold. Next: raise page coverage (Phase 4b), starting with the steps below.

### 1. Where Phase 4 stands
- Decisions D50 to D57 (all 2026-12-13): scope (D50), tie rule under about 3 points plus hand-check (D51), same prompt p4 and thinking off (D52), done criteria (D53), Promptfoo toy (D54), LLM-as-judge on disagreements (D55), Gemma 3 12B as a third extraction model (D56), video ports count inputs only with outputs as their own type (D57, decided, not built).
- Assumptions: #26 (p4 leans to the 4B), #27 (LLM judge can stand in for a person, to check), #28 (coverage is limited by the model: **broke**), #10 note (page-wins rule never measured).
- Results, same 20 dev products (`--only-present`):

| | 4B Instruct | 8B | 4B Thinking | Gemma 3 12B |
|---|---|---|---|---|
| Accuracy | 97.4% | 94.9% | 97.0% | 97.3% |
| Hallucination | 1.2% | 1.9% | 1.2% | 1.2% |
| Coverage | 54.9% | 55.0% | 54.0% | 53.8% |
| Rejected | 9.9% | 24.0% | 6.8% | 17.8% |
| To review (of 20) | 12 | 14 | 12 | 14 |
| Text tier, s per product | about 8.5 | about 10 | about 173 | about 22.5 |

- 8B on all 100 dev: accuracy 96.3% (4B 97.9%), hallucination 1.0% (same), coverage 46.7% (47.2%), rejected 25.8% (9.6%), 74 to review (63), 1 timeout (ic-118598281).
- Finding: bigger models put the wrong kind of value into empty fields. The 8B puts resolution, aspect ratio or curvature into screen size ("QHD", "1500R"); Gemma works the size out from the model name (GS27FA = 27) and once invented a quote. The 4B leaves it empty. Code checks caught every case; the cost is more review.
- Thinking: no gain at about 20 times the time.
- **Model decision (D58) on hold.** Claude's recommendation if decided today: keep the 4B Instruct (ties on quality, fastest, fewest to review, only one proven on test). Note: at 97.9% dev accuracy no model can beat it by 3 points, so the tie rule makes it nearly unbeatable on accuracy; coverage is where a model could win, once pages allow it.
- VR's predictions and their outcomes are in the private learning log.

### 2. Hand-check (D51) and judge (D55)
- Sheet (private): `data/runs/handcheck-dev20.csv`, 7 values on 3 products (ViewSonic VG2757V-2K ports, MSI Optix MAG271C ports, Acer Nitro XZ2 resolution), model names hidden; mapping in `handcheck-dev20-key.csv` (don't show VR before scoring). VR filled it 2026-12-13.
- Settled: ViewSonic USB-A answer key wrong (page 3, key 1); Acer resolution model wrong (key right); MSI rows match the key; ViewSonic DP = 1 under D57 (key right, models wrong).
- Open: ViewSonic USB-C. The datasheet says "USB Type C 2" without up/down; one is the 90 W laptop port (upstream), so probably 1 under D32. Claude suggested marking it unclear; VR has not decided.
- Gemma added no new disagreements on the 20 products.
- Not done: score the hand-check per model; run Gemma 3 12B as judge on these 7 values (D55; Gemma never judges its own answers) and compare with VR.

### 3. Phase 4b kickoff (rule 10), done 2026-12-13, building not started
**Bottleneck:** with a usable page about 69% of dev fields are filled (56% on test), without one about 25%. 38 of 100 dev and 34 of 100 test products get one.

| Why no usable page | Dev | Test | Main brands | Fix | Network | Risk |
|---|---|---|---|---|---|---|
| Used (exact match) | 38 | 34 | Philips, Lenovo, iiyama | | | |
| Not saved: timeout | 20 | 12 | Acer 29, HP 3 | D: polite retry probe; if Acer blocks bots, off-limits | yes | unknown, biggest swing |
| Saved, wrong page (ASUS "All series", Samsung category pages, support homes, another product) | about 10 | about 8 | ASUS, Samsung, BenQ, Lenovo, NEC | C: find the real product URL | yes | low |
| Not saved: 403 or 401 | 12 | 12 | LG, Fujitsu, MSI | off-limits (Phase 2 rule: never get around a block) | | |
| Saved, family manual (name not on page 1) | about 5 | about 5 | BenQ, EIZO, HP | B: look beyond page 1, model-scoped | no | medium; manuals are long, no chunking (8,192-token guard) |
| Saved, several models on one page | 4 (+1 ambiguous) | 4 | Dell, HP, Lenovo | B: model-scoped extraction (D45) | no | medium to high |
| Saved, name variant (iiyama -W1 vs -1, Philips 241B4LPCB vs 241B4LPC, Samsung code vs marketing name, EIZO -BK) | about 3 | about 6 | iiyama, Philips, Samsung, EIZO | A: smarter name matching | no | medium, needs break-it |
| Not saved: 404 or not found | 2 | 20 | Samsung, Lenovo, NEC, HP | C: search again | yes | low |
| Not saved: HP certificate error | 4 | 2 | HP | E: other HP URLs; never switch off certificate checks | yes | low |

- **Ceiling (dev):** 14 off-limits (blocked or no page), so the theoretical max is about 86. Realistic about 55 to 65, mostly depending on Acer. Cheap and safe fixes only: about 45 to 55.
- **Pointless if:** Acer is a deliberate bot block and searching finds few real URLs (ceiling about 50); or any loosening creates a wrong-product match (target stays 0).
- **New assumption to log (#29):** the input's `model_number` is the model code. Often it is a part or SKU code (BenQ 9H.LCGLB.QPL, Acer UM.KX1EE.F01); matching works because the name comes from the title.
- **Proposed order (VR to confirm):** (1) A, matching fixes on pages already saved, designed on dev, with break-it; (2) D, retry 2 or 3 Acer URLs once, politely (ask VR first, network); (3) C, search again for real URLs (ask first); (4) B, model-scoped extraction for multi-model pages and manuals; (5) rerun the 4B on dev, measure page share and coverage, then decide on rerunning the model comparison. Rule changes are designed on dev only; test is scored once at the end.
- **Open questions for VR:** (a) start with A and the Acer probe? (b) is about 50 products with a page enough to rerun the model comparison? (c) retailer pages as a second source (open since Phase 1): in or out?
- The 60 to 70% figure is not a target: measure the ceiling first, then decide.

### 4. Process change (VR, 2026-12-13)
- Second big miss after the generic engine (D46): a costly assumption nobody wrote down. A "coverage ceiling estimate" carry-over from 2026-12-06 was never done.
- CLAUDE.md rule 10 (local) now adds, at every phase start: a measured bottleneck question (does this phase move it, what result makes it pointless) and a review of every carry-over in this file. Claude's memory says the same.

### 5. Setup and tools
- **Worktrees:** this session ran in `.claude/worktrees/status-handoff-review-b84f88` on branch `claude/status-handoff-review-b84f88`; private files live only in the main folder, and the worktree's `data/library`, `data/runs`, `data/raw` and golden CSVs were symlinks to it. That confused the file tree and Obsidian. **Start the next session in the main folder without a worktree**, if the app offers it. All of today's commits are on `main` and pushed (413897a), except this handoff note (see below).
- Models in Ollama: `qwen3:4b-instruct-2507-q4_K_M` (pipeline), `qwen3:8b-q4_K_M`, `qwen3:4b` (Thinking), `gemma3:12b` (8.2 GB), `nomic-embed-text`. 16 GB RAM: one model at a time.
- Run options: `--model NAME`, `--think` (600 s timeout and 32k context, thinking runs only), `--limit N` on both tiers, `--only-present` on the scorer.
- Run files (private, `data/runs/`): `dev-8b-text`, `dev-8b-page`, `dev20-4bt-*`, `dev20-gemma-*`, `dev20-4b-page`, `dev20-8b-page` (subsets), score files `*-score.txt`.
- Promptfoo 0.126.0 installed in `toys/promptfoo/` (0.128 needs Node 24.15+; Mac has 24.7). Telemetry off via `PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1`. Toy run (D54) not done.
- Numbers saves `.csv` files as `.numbers`; use File, Export To, CSV.

### 6. First in the new session
1. Quiz per rule 11 (revisit items due 2026-12-16; random questions any time).
2. Read this note, `docs/assumptions.md` (#26 to #28), `docs/decisions.md` (D50 to D57), the learning log's 2026-12-13 entries.
3. Ask VR the three Phase 4b questions above, one at a time; then log #29 and start step A.

### 7. Later (not blocking Phase 4b)
- Settle hand-check row 3; score the hand-check; Gemma judge (D55) against VR.
- Build D57 (prompt p5, answer key for 4 dev and 5 test products) after the model decision.
- Model decision (D58) after the page coverage rerun; test set once with VR for the finalists.
- Phase 4 results doc (`docs/phase4-results.md`), written once at the end.
- Promptfoo toy (D54). VR's coverage questions (parked). Is the quote rule too strict for screen size (Gemma's "27" from a model name was right but unstated)?

## Handoff note (end of session 2026-12-09): older

**Where things stand**
- Phases 0 to 3 signed off. Spec docs reviewed and pushed. Open questions on them answered (D48). Second category deferred until after Phase 4 or 5, before Phase 6; which category is open (D49).
- Plan (VR): Phases 4 to 7 back to back. Size estimate from measured pace: about 55 to 75 hours (see "Size of what is left" above).
- New working rules 11 to 16 in CLAUDE.md (local): start each session with the 10-minute quiz (rule 11) from the revisit list; first quiz is due 2026-12-10. Add anything handed over or parked to the revisit list (rule 14). Short replies, one question at a time (rule 15).

**Phase 4 (model benchmark): kickoff in progress, nothing built**
1. Assumptions check (rule 10) given, waiting on VR. Most important: #7 (100 test products can't separate models a point or two apart; proposed: gaps under about 3 points count as a tie, or grow the golden set first) and a new one, "prompt p4 is fair to every model" (tuned on the 4B Instruct, high cost). Also new: "LLM-as-judge can be trusted" (check it against the scorer first). #14 (temperature 0 repeats) needs checking for Thinking models. Add the two new assumptions to `docs/assumptions.md` once VR confirms them.
2. Proposed runs, each changing one thing from the baseline (4B Instruct 2507, Q4_K_M): A = Qwen3 8B Q4 with thinking off (size; not perfectly clean, the 8B is a different release), B = `qwen3:4b` Thinking (already installed), C = 4B Instruct Q8 (compression). Downloads about 9 GB: check exact tags in the Ollama library first and ask VR (network).
3. VR's prediction pending (rule 3): which of size, thinking, compression moves accuracy most and least.
4. Then: fundamentals block (rule 6: eval tool, LLM-as-judge, what a tie means), done criteria, toy, runs. Pick 3 or 4 comparisons, not the whole Phase 4 list.

**Small things:** git prints "'credential-manager' is not a git command" on push (harmless). The unknown-category check has no test.

## Handoff note (end of session 2026-12-08): older

**Where things stand**
- Phase 3 signed off by VR 2026-12-08 and pushed (GitHub `main` at f39a9db). Results: `docs/phase3-results.md`.
- After sign-off, the spec docs were written and committed (d584d42), **not pushed yet**: `docs/functional-spec.md` (new), `spec.md` renamed to `docs/requirements.md`, `extraction-spec.md` renamed to `docs/phase1-extraction-design.md` (history), decisions numbered D1 to D47 with an index, Phase 1 summary opening, README "Stack" and docs map. 154 tests pass.
- The repo is still private on GitHub; switching it to public is VR's own click. A license is optional, later.

**First in the new session**
1. Read this file, `docs/assumptions.md`, `docs/decisions.md` (index first), `docs/learning-log.md` (local only).
2. Ask VR the open questions above (impact vs priority, non-English text, `not_applicable`, label skim, Phase 0 write-up). VR had not answered the impact question when the session ended.
3. Ask VR to explain back: when to open `requirements.md` vs `functional-spec.md`, and what else moves if the "Full HD" mapping in `settings.toml` changes (answer: the answer key, since both go through the same normalizer).
4. Push d584d42 once VR has reviewed the docs (memory rule: push about every 2 hours, inform after).

**Then: the food category (Open Food Facts)** (deferred 2026-12-09, D49; order below kept for when a second category starts): assumptions check first (CLAUDE.md rule 10; #2, #3, #4 matter most: field types, non-English, barcodes instead of model numbers), VR designs the fields and rules in plain English, new field types (yes/no and list), an Open Food Facts golden set builder (network: ask VR first), barcode matching. Phase 4 (model benchmark) order relative to food is VR's call.

**VR on their own:** Phase 3 readings and the calibration toy exercises (`toys/calibration_toy.py`), planned 2026-12-09.

**Small things noticed:** git prints "'credential-manager' is not a git command" on push (a login helper in VR's git settings that isn't installed; push still works; changing it is VR's call). The unknown-category check has no test.

## Handoff note (end of session 2026-12-06, older)

**Read order:** this file, `docs/assumptions.md` (what we take as true; review at the start of each phase), `docs/decisions.md` (newest entries at the top; everything from 2026-12-06 is Phase 2), `docs/library-pilot.md` (pilot findings and scores), then `docs/requirements.md` (fields, rules, scoring) and `docs/functional-spec.md` (behavior, constraints, impact areas).

**Where Phase 2 stands**
- Two toys: `toys/embedding_toy.py` (hand-made vectors, VR added a "brand" number) and `toys/embedding_real.py` (nomic-embed-text). Lesson that drives the design: embeddings rank a sibling model almost as high as the right one and treat model numbers as nothing special.
- Design decided by VR (all in decisions, 2026-12-06): manufacturer pages and spec sheets only (retailers leak Icecat); exact model-name match first, embedding search only when that finds nothing; anything not exact never fills fields, it goes to review as a "possible match" with pre-filled values, after the reviewer first confirms the product identity; never the wrong product over more fields; model name (from the title) is the match key, part code optional; full name incl. suffix must match; name must be in the page title or main heading (PDF: first page); pages are plain downloads plus PDF spec sheets, blocked or JavaScript pages are "not found", never disguise the client; dimensions only if the quote clearly says without stand; USB-A counts downstream ports only; unclear = blank and flagged; conflict = flagged, manufacturer page wins.
- Done criteria for Phase 2 are agreed (list below).
- Built: `enrichment/library.py` (saved page text, identity check), `enrichment/library_pilot.py` (fetch once, 2 s apart, honest client name), `enrichment/page_tier.py` (page-only model call through the Phase 1 checks, merge with Phase 1 text answers, `--answers-from` replay), guards in `checks.py`/`extract.py`. 69 tests pass (`uv run python -m unittest discover tests`).
- Pilot result (10 dev products, one per top brand): page found by search 10/10, downloaded 6/10, exact match 4/10 (Philips, Lenovo PDF, iiyama, Dell PDF). On those 4: coverage 32% to 73%, hallucination 0% after the guards (`dev-page-b`).

**Runs to know (all local in `data/runs/`)**
- `dev-p3-a`, `test-p3-a`: final Phase 1 runs (real model answers). `*-p3-fix1`: replay with the In-Plane-Switching fix. `*-p3-fix2`: replay with the guards (no score change). Current Phase 1 baseline for comparisons: `dev-p3-fix2`.
- `dev-page-a`: page tier, real model calls on the 4 matches. `dev-page-b`: replay of those answers with the guards. `dev-p3-fix1-pilot10`: the 10 pilot rows only (helper file).
- The scorer's command line counts all 100 products (missing rows count as not found). To score a subset, filter both the output rows and the answer key, then call `load_answers`, `score`, `summarize`, `print_report` from `enrichment/score.py`. Worth turning into an `--ids` option.

**Next task: scale the library to 200**
1. Find a manufacturer page or PDF spec sheet for each of the 200 golden products (dev and test). Pilot method: web search restricted to the brand's own domain. Consider per-brand URL patterns to cut searches (iiyama `iiyama.com/gl_en/products/<model>/`, Lenovo PSREF PDF `psref.lenovo.com/syspool/Sys/PDF/ThinkVision/<name>/<name>_Spec.PDF`). Store URLs in a committed CSV like `data/library_pilot_urls.csv`; pages stay in `data/library/` (gitignored).
2. Add sibling pages as distractors (done criterion 1), so wrong-product matches can actually happen.
3. Test-set pages may be fetched, but test scores are looked at once, at the very end (done criterion 7).
4. `page_tier.py` still has pilot shortcuts to remove: it reads only the pilot IDs (`PILOT_IDS`), deletes its output file on each run (no resume), and has no random 10% review sample.
5. Expect: blocks (LG, MSI 403; Acer timeout), JavaScript shells (Samsung, Lenovo HTML), PDFs that work. HP failed on a certificate error in our Python (curl works); a fix likely needs the `certifi` package, which is an install: ask VR first.
6. VR approved scaling to 200 on 2026-12-06. It uses the network (searches, downloads): tell VR before starting and report every command.

**Open items and small details**
- Prompt for pages is p3 plus a "Manufacturer page" section (`p3-page`). It still says ports "inputs and outputs count" and doesn't steer the model to the "without stand" row (Philips has one, the model took the with-stand row). A page prompt change = new version and a real run; parked until the library is larger.
- Identity check gaps seen: Samsung titles carry an "L" prefix (LS27R652FDU) that the page may not show (S27R652FDU); BenQ only had a family user manual (correctly not matched).
- Value check gaps seen: iiyama "Diagonal 21.5" (unit only in the table heading) is rejected; Philips two-tone cabinet (black front, white rear) is rejected as color.
- Long pages: iiyama text about 16,000 characters, 24 s per call; the context guard (8,192 tokens) stops a page that is too long. Chunking is not built.
- Not built yet: fuzzy tier (embedding search, possible matches for review), the review output, break-it test (remove one page, result must be not found or review), test set run, Phase 2 write-up.
- Parked definitions: multi-color products (first color vs main color), "Ultrawide 4K" mapping.
- Carry-overs: hand-check the other 70 dev products (and some test) before Phase 7; re-verify doubtful hand-checks (ViewSonic, iiyama G2445HSU, Philips 221S3UCB); coverage ceiling estimate.
- Phase 4 list: 4B vs 8B, Instruct vs Thinking, Q4 vs Q8, Llama/Granite, a hosted model, 1 vs 7 calls, Ollama vs MLX, bigger golden set. Phase 6 list: a vector database (skipped in Phase 2: numpy is enough at this size).

**Tools in use**
- Models: Ollama `qwen3:4b-instruct-2507-q4_K_M` (pipeline), `qwen3:4b` (Thinking, Phase 4), `nomic-embed-text` (embeddings). Start Ollama before runs. Libraries: numpy, pypdf. Full stack and why each part: README, "Stack".

## Done
- Tools installed: Homebrew, git, GitHub CLI (logged in), Python 3.13, SQLite, uv 0.13.10, Ollama 0.40.18
- git identity set: name VR, GitHub noreply email
- Repo on GitHub, private for now: `github.com/vigneshr07/product-enrichment-engine` (2026-12-01)
- Notes files created: decisions, status

## Phase 0 progress
- [x] Dataset: Open Icecat
- [x] Toy golden set: 10 monitors by hand in a spreadsheet (lessons in decisions: conflict rule)
- [x] Create free Open Icecat account
- [x] Pick category and fields: monitors, 8 fields (see decisions)
- [x] Fetch a few sample monitors from Icecat and confirm the 8 fields exist (4 of 5 found; all 8 fields present)
- [x] Spec and done criteria (spec v2 agreed, `docs/requirements.md`)
- [x] Build golden set: 200 monitors (26 brands), plain seller-style input, 100 dev / 100 test, frozen in `data/golden/ids.csv`
- [x] Scoring decisions: WVA maps to other, TFT skipped; screen size from cm; corrections file for answer key fixes
- [x] Scorer code (`enrichment/score.py`)
- [x] Code tests: 22 passing (`uv run python -m unittest discover tests`)
- [x] Dummy baseline through the scorer: 0% coverage, 0% hallucination, accuracy undefined (dev set)

## Phase 1 progress
2. [x] VR: Ollama running, models pulled. Phase 1 model: `qwen3:4b-instruct-2507-q4_K_M` (see decisions)
3. [x] Toy version: 2 dev monitors by hand (iiyama: 4 filled, 1 near miss, 0 inventions; Dell: empty description, brand only, no memory leak)
4. [ ] VR designs the extraction logic in plain English; Claude builds it. Design done 2026-12-02 (`docs/phase1-extraction-design.md`); build not started.
5. [x] Agree Phase 1 done criteria (2026-12-02, see below)
6. [x] Build the one-call pipeline per `docs/phase1-extraction-design.md` (2026-12-02). Files: `prompt.py`, `llm.py`, `checks.py`, `extract.py`, `run.py` (`decode.py` later dropped). 51 tests passing.
7. [x] First full dev runs: dev-p1-a (found check bugs), dev-p1-b (clean run, 13 min, about 8 s per product), dev-p1-c (dev-p1-b's answers replayed with the panel fixes). Outputs in `data/runs/` (local only).
8. [x] Dev scores reviewed. Decoding dropped after the decode.py review; current dev baseline is dev-p1-d: hallucination 1.5%, accuracy 89.6%, coverage 32.0%.
9. [x] Error analysis (12 wrong values sorted into model / text / definition) and prompt p2, with a color-word check. Current dev baseline: **dev-p2-a** (prompt p2): hallucination 1.1%, accuracy 93.8%, coverage 31.1%, flagged 47 of 100.
9b. [-] One-call vs seven-call experiment: moved to Phase 4.
10. [x] Dell answer-key fix (VR), hand-check of 30 dev products (`docs/hand-check.md`, 6 corrections), final prompt p3, test set scored once (`test-p3-a`), baseline write-up (`docs/phase1-baseline.md`).
11. [x] VR reviewed the baseline report and signed off Phase 1 (2026-12-02).

## Start of Phase 2 (to do)
- [x] Phase 2 started 2026-12-06. Phase 2 explained on 2026-12-02: strict tier, fuzzy tier, reference library (leakage rule, distractors), wrong-product match rate.
- Open design questions: reference source (manufacturer only or retailers too), when a fuzzy match is good enough, more fields vs never the wrong product.
- Agree Phase 2 done criteria.
- First: normalizer fix for "In-Plane-Switching" (found on test), re-scored by replay.
- Parked definition questions for VR: multi-color products (first color vs main color); "Ultrawide 4K" mapping.

## Phase 2 progress
2. [x] Toy 1: hand-made vectors (`toys/embedding_toy.py`), VR added a brand dimension
3. [x] Toy 2: real embeddings with `nomic-embed-text` (`toys/embedding_real.py`)
4. [x] Design decisions: manufacturer pages only, exact model number first then embeddings, anything not exact goes to review (see decisions, 2026-12-06)
5. [x] Done criteria agreed (below)
6. [x] First task: "In-Plane-Switching" normalizer fix, re-scored by replay (test-p3-fix1: panel hallucination 1.3% to 0%, overall 1.2% to 1.1%, accuracy 90.4% to 90.9%; dev unchanged). Fix was found on test, so this is not a fresh test score.
7. [x] Library pilot on 10 dev products (`docs/library-pilot.md`): 4 exact matches; strict tier built end to end on those 4 (`library.py`, `page_tier.py`), coverage 32% to 78%, 2 wrong values (with-stand dimensions, upstream USB counted as USB-A)
8. [x] VR decided the guards (without stand only, downstream USB only, unclear = blank and flagged). Replay dev-page-b: hallucination 4.5% to 0% on the 4, coverage 78% to 73%.
9. [x] Library scaled to all 200 (dev 52 found, test 43 found, 22 siblings); library search (decisions 2026-12-07).
10. [x] Dev fixes decided by VR (spec-sheet inch size, decimal comma, unit from quote, stand positions, several-models pages to review, page errors to review): dev-page-e hallucination 2.4% to 1.3%, accuracy 92.2% to 97.0%.
11. [x] Fuzzy tier (`enrichment/fuzzy.py`, threshold 0.70): dev 2 of 5 right, test 2 of 11.
12. [x] Break-it on the real library (`enrichment/break_it.py`): 0 of 38 filled from another page.
13. [x] Test scored once (`test-page-a`) and write-up (`docs/phase2-results.md`). Remaining items carried forward are listed there.
14. [x] Wrong-product check built into the scorer after VR's review (dev 38 of 38 own page, test 34 of 34).

## Phase 2 done criteria (agreed 2026-12-06)
1. Reference library: manufacturer pages or spec sheets for the 200 golden monitors, fetched once and frozen locally (gitignored), plus sibling pages as distractors.
2. Strict tier: exact model-number match after cleanup (case, spaces, hyphens); a different suffix is not exact. Code tests, including suffix cases.
3. Fuzzy tier: embedding search (nomic-embed-text, numpy, no vector database). Matches go to review as "possible match", never fill fields.
4. Extraction from a matched page with the Phase 1 checks (quote first, quote on the page, value readable from quote). Page vs product text disagreement gives `conflict`; manufacturer page wins.
5. Dev scored against the Phase 1 baseline per field: wrong-product match rate for auto-filled values (target 0), hallucination, accuracy, coverage, fuzzy suggestion precision.
6. Break-it: remove one product's page; result must be not found or review, never the sibling's specs.
7. Test set scored once at the end, plus a short write-up.

## Phase 1 done criteria (agreed 2026-12-02)
1. Pipeline runs end to end on all 100 dev monitors: CSV in, CSV out, no crash, no human help.
2. Follows `docs/phase1-extraction-design.md`, with code tests for the new parts (value-vs-quote check, decoding, review flags).
3. Dev run scored: hallucination rate, accuracy, coverage, per field and overall.
4. ~~One-call vs eight-call experiment~~ Moved to Phase 4 (2026-12-02, see decisions). Phase 1 uses one call per product.
5. Answer key checked: Dell S2719DGF refresh rate fixed in `corrections.csv`; hand-check of 30 products (the other 70 later).
6. Test set scored once, at the end, after all tuning.
7. Short baseline write-up in docs: scores, worst fields, error types, what Phase 2 should fix.

No target score. Success means low hallucination; low coverage is expected from text-only input.

## Phase 0 open items carried into Phase 1
- [x] Dell S2719DGF refresh rate: fixed in `corrections.csv` (done in Phase 1)
- [~] Hand-check: 30 of 100 dev done in Phase 1; the other 70 carried forward (see Start of Phase 2)

## Environment notes
- Ollama server runs (`ollama serve`, uses the M2 Pro GPU via Metal). Models downloaded: `qwen3:4b-instruct-2507-q4_K_M` (Phase 1 model) and `qwen3:4b` (Thinking, kept for Phase 4).
