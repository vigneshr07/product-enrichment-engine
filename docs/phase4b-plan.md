# Phase 4b plan: page coverage

Written 2026-12-14, before any building. Planning only. Status of each item lives in `docs/status.md`; decisions go to `docs/decisions.md` as they are made.

**In one line:** coverage is limited by how many products get a usable manufacturer page (38 of 100 on dev, 34 of 100 on test), not by the model. Phase 4b raises that number without ever filling a field from the wrong product.

**Starting numbers (4B Instruct, prompt p4, the pipeline model per D58):**

| | Dev (100) | Test (100, Phase 3, scored once) |
|---|---|---|
| Products with a usable page | 38 | 34 |
| Coverage | 47.2% | 41.3% |
| Accuracy | 97.9% | 93.0% |
| Hallucination | 1.0% | 1.2% |
| Products to review | 63 | 63 |
| Wrong-product page matches | 0 | 0 |

Coverage split on dev: 74.7% of fields filled with a usable page, 27.2% without. So each product that gains a page adds about 0.5 points of overall coverage.

**Changed after VR's review (2026-12-14, D63):** pages first, then one extraction run. Order: Acer probe, URL search (regional manufacturer sites included), name matching; then steps 4 and 5 (extraction fixes and definitions); then ONE 4B dev run; then test once. The 48-product floor (criterion 1) and the stop rule (section 1b) are dropped: every product ends 4b with a usable page or a recorded reason why not. Q0 is settled by this order. Q11 (retailers) is asked next, before the search.

---

## 1. Phase-start checks (CLAUDE.md rule 10)

### 1a. Assumptions 4b leans on

Cost to undo: low (a setting or one function), medium (one module, or a rerun), high (touches the design, many files, or the golden set).

| # | Assumption | Cost | Where it stands | What 4b does with it |
|---|---|---|---|---|
| 28 | Coverage is limited by the model | high | **Broke** 2026-12-13 | The reason 4b exists. 4b works on pages, not models. |
| 30 | With a page, a bigger model fills more fields | medium | **Does not hold** (checked 2026-12-14) | Only the 4B is rerun in 4b; no model comparison after it (D58). |
| 3 | Input is English text | high (for the design); low for the 4b question | **Partly broke**: Chinese, German, Danish, Estonian pages exist; several right values were blocked on them | Question Q7 below: allow quotes from non-English pages when the number and unit are clear? |
| 10 | The manufacturer page is the most trusted source | medium | **Weakened, still unmeasured**: page wins every conflict, never checked how often it is right | 4b adds pages, so more conflicts will be decided by this rule. Proposed: hand-check 10 logged conflicts during the dev analysis (step 9). |
| 12 | A page fits in the model's context (8,192 tokens) | medium | **Partly broke**: 5 dev pages too long, go to review | Step 12 (manuals) depends on it: send only the part of a long manual that names our model. |
| 29 | The input's `model_number` is the model code | medium | **Often false**: often a part code (BenQ 9H.LCGLB.QPL, Acer UM.KX1EE.F01) | Name matching (step 6) must keep using the name from the title. Acer URLs are built from part codes, and the part code on Acer's newer pages can differ from ours (UM.QV7EE.A11 vs .004), so URL patterns may not work for Acer. |
| 6 | The answer key (Icecat) is right | high | **Partly broke** | More pages means more page vs Icecat disagreements. D57 corrects the key for 9 products from their pages. |
| 7 | 200 products are enough to measure | high | **Strained** | The 3-point tie rule (D51) was for comparing models. For before and after on the same 100 products with a model that gives the same answer every time, a 2-point gain is real, not luck. Whether it carries to new products is what test tells us. |
| 8 | Scoring test once per phase keeps it unbiased | medium | **Wears out** | 4b scores test once more. A fresh holdout is still needed before Phase 7. |
| 11 | Pages are fetched once and don't change | low | Holds for a frozen library | Newly fetched pages get a fetch date; reruns use the saved copy. |
| 14 | Same prompt, same answer: saved answers can be replayed | medium | Holds | Code-only fixes are measured by replay (free). Prompt p5 (D57) and newly matched pages need a real model run. |
| 16 | A quote found word for word means the value is supported | high | Holds for invention; **fails for sibling rows** | Multi-model pages (step 12) are exactly where a real quote belongs to the wrong model. Break-it covers this. |
| 9 | Icecat-generated text is the only leak | high | Holds | Stays true only if retailer pages stay out (question Q11). |

**New assumptions to add to `docs/assumptions.md`** (proposed; the main session adds them once VR agrees):
- **#31** Acer's timeouts mean a slow or overloaded site, not a deliberate bot block. Cost: medium (Acer is the biggest lever, 20 dev and 12 test products). Check: the Acer probe.
- **#32** A name variant (iiyama -1 vs -W1, Philips 241B4LPCB vs 241B4LPC, EIZO -BK) has the same specs except perhaps color. Cost: high if wrong (it creates wrong-product fills). Check: per pattern, with break-it against siblings.
- **#33** Dev and test fail to get pages for the same reasons. Cost: medium. **Already doubtful:** 404s are 2 on dev but 20 on test, because test URLs were never searched again after a pattern failed (D36). So the cheap fixes will help dev more than test, and the URL search will help test more. Expect the two sets to move differently.

### 1b. The measured bottleneck

- **What limits the headline numbers:** page share. 38 of 100 dev products have a usable page. With one the 4B fills 74.7% of fields, without one 27.2%. Four models all land within 3 points of each other in both groups (#30), so the model is not the limit.
- **Does 4b move it?** Yes, directly. The levers, from the 2026-12-13 kickoff table (dev counts, about 0.5 coverage points per product gained):

| Lever | Dev products | Possible coverage gain (dev) | Network | Step |
|---|---|---|---|---|
| Acer timeouts | 20 | up to about 9.5 points | yes | 3 (probe), 11 |
| Wrong page saved (ASUS, Samsung category pages, support homes) | about 10 | about 4.5 | yes | 11 |
| Family manuals and several models on one page | about 9 | about 4 | no | 12 |
| Name variants | about 3 | about 1.5 | no | 6 |
| 404s and HP certificate errors | 6 | about 3 | yes | 11 |
| Value checks that block right values (screen size, color, D60, D61) | n/a | about 1.5 to 2 | no | 4, 5 |
| Blocked (403 LG, Fujitsu, MSI) | 12 | 0: off-limits | | none |

- **Ceiling:** about 86 dev products (14 are blocked or have no page). Realistic about 55 to 65, mostly depending on Acer. Without the network steps: about 45 to 50.
- **What result would make 4b pointless:** (a) the Acer probe shows a deliberate block (Acer becomes off-limits) **and** the URL search finds few real pages, so dev page share ends near 45 to 50 and coverage rises only 4 to 6 points; or (b) any loosening creates a single wrong-product match. Proposed stop rule: if after the cheap part plus the Acer probe the projected dev page share is under 45, skip the deeper network work, write up why, and close 4b.

### 1c. Carry-overs in `docs/status.md`

Every open carry-over, and whether it blocks 4b:

| Carry-over | Blocks 4b? | Where it goes |
|---|---|---|
| Phase 4 results doc (`docs/phase4-results.md`) not written | No, but Phase 4 is not closed without it | Main session, before 4b starts |
| Promptfoo toy (D54) | No | Phase 4 close (main session) |
| Hand-check row 3 (ViewSonic USB-C), hand-check per model, Gemma judge | No: all done 2026-12-14 (learning log, D55); `status.md` still lists them as open | Main session marks them done |
| D57 build (prompt p5, outputs as own type, answer key for 9 products) | No, it is part of 4b | Step 4 |
| Model decision (D58) | No: decided | Done |
| 2026-12-13 open question (a) start with A and the Acer probe | No: settled by the accepted order | This plan |
| 2026-12-13 open question (b) is about 50 products with a page enough to rerun the model comparison? | No: moot, no model rerun after 4b (D58) | Closed |
| 2026-12-13 open question (c) retailer pages as a second source | **Yes, for step 11**: it decides where the URL search may look | Question Q11, before step 11 |
| Refresh rate break-it gap (Lenovo "Refresh Rate 144Hz" names no resolution and gets through) | No, but in scope | Question Q2, step 5 |
| Parked definitions: multi-color products, "Ultrawide 4K" | No, in scope | Questions Q1, Q3 |
| iiyama "Diagonal 21.5" (unit only in the table heading); Philips two-tone cabinet rejected | No, in scope | Steps 4 and 5 |
| Samsung "L" prefix; BenQ family manual only | No, in scope | Steps 6 and 12 |
| Chunking long pages (parked since Phase 2) | No, in scope | Step 12 |
| Test library thinner than dev (pattern 404s on test never searched, D36) | No, but it biases the test result | Step 11 searches test the same way as dev |
| Assumption #10 (page-wins rule never measured) | No | Small check in step 9 (VR's call) |
| Hand-check the other 70 dev products; re-verify Philips 221S3UCB | No | Before Phase 7, as planned |
| Parked explain-back: if the "Full HD" mapping changes, what else moves? | No | Revisit list (rule 14). Q1 touches the same mapping, so it is a good moment to do it. |
| Is the quote rule too strict for screen size (Gemma's "27" from a model name)? | No | Stays out of 4b: decoding model names was dropped (D23) |
| VR's coverage questions (parked) | No | Ask VR whether 4b answers them |
| Phase 4 list leftovers (1 vs 7 calls, Ollama vs MLX, bigger golden set); vector database (Phase 6) | No | Their phases |
| git "credential-manager" message; unknown-category check has no test | No | Phase 5 (hardening) |

---

## 2. Scope

VR wants all of 4b done. Two parts.

### Part 1: cheap part (no network except the Acer probe), about 8 to 11 hours
Everything in the "Phase 4b design list" of `docs/status.md`:
- **Decided, to build:** D57 (video ports count inputs only; "DP out" and "HDMI out" are their own types; prompt p5; answer key checked for 4 dev and 5 test products), D60 (reject a resolution quoted from "up to"), D61 (sort dimensions into width x height x depth, in pipeline and scorer).
- **Screen size fixes** (VR confirms each): read "23.8-in"; read Chinese units ("19 吋", "25 英寸"); read iiyama "Diagonal 21.5" when the unit sits only in the table heading; a range check against impossible sizes. **Correction to the design list:** "reject over about 60 inches" would block a real value, because the dev answer key has a 65-inch monitor (165.1 cm). Proposed limit: reject above 100 inches or below 10 (the 8B's bad value was 102).
- **Color fixes** (VR confirms each): reject color depth ("16.7M", "1.07 billion colors") as a color; find why "Raven black" was blocked although right.
- **Open definitions:** decided one at a time by VR when the field is built (section 5).
- **Name matching** for name variants.
- **Acer probe:** fetch 2 or 3 Acer URLs once, politely, with our honest client name. Network: ask VR first.

### Part 2: the rest (network and harder extraction), about 8 to 12 hours
- **Search again for real product URLs:** wrong pages saved (ASUS, Samsung category pages, support homes, another product), 404s, HP pages on a host with a valid certificate (never switch off certificate checks, D33), and Acer if the probe says it is allowed. On dev **and** test, same method. Manufacturer sites only unless Q11 changes that.
- **Extraction scoped to one model** on pages that list several models (reopens D35) and on long family manuals (reopens part of D31 and the 8,192-token limit, #12).

### Out of scope
- Getting around a block (403 LG, Fujitsu, MSI): never (D30).
- A headless browser, a second model, a model comparison, a hosted model (D58, D59).
- Loosening value checks across the board: ruled out 2026-12-14 (letting all blocked values through: accuracy 98.2% to 85.7%, hallucination 1.4% to 11.8% on page products).

---

## 3. Order of work

**Agreed by VR:** build all cheap fixes together, then ONE 4B dev rerun to measure them, then the network steps, then test scored once at the end of 4b.

**Why this order:**
- **One rerun for all cheap fixes** saves model time and keeps one clean "before vs after" for the cheap part. Prompt p5 (D57) needs a real run anyway, so the other fixes ride along.
- **Cheap before network:** the cheap fixes are certain and small; the network steps are uncertain and slower. Measuring the cheap part first shows what is left for the network to win.
- **Test once, at the very end:** every rule is designed on dev. Scoring test earlier would let test results shape rules, and the test number would stop meaning "new products".

**Two proposals inside that order (VR to accept or change):**
- **Replay before the rerun (free, no model):** code-only fixes (D60, D61, screen size, color, the new definitions) can be measured by replaying saved answers first. That splits "what the checks did" from "what prompt p5 and new pages did". Same one rerun afterwards.
- **Acer probe first (step 3), not after the rerun.** It is 30 minutes and decides whether Part 2 is worth most of its hours (Acer is up to 9.5 of the possible points). Rule 10 asks what would make the phase pointless; the probe is the cheapest way to find out. If VR prefers the agreed order, it moves to the start of Part 2 and nothing else changes.

**Before and after must use the same ruler.** D61 changes the scorer and D57 changes the answer key. So the Phase 4 baseline is rescored first (replay, no model) with the new scorer and corrected key; otherwise part of the "gain" is only the ruler changing.

### Steps

| Step | What | Network | Model | Hours |
|---|---|---|---|---|
| **Part 1** | | | | |
| 1 | Fundamentals block and toys (below); VR reads this plan | no | no | 0.5 to 1 |
| 2 | Rescore the Phase 4 dev baseline with the new scorer and corrected key (after steps 4 and 5 touch scorer or key); this is the "before" | no | no (replay) | 0.25 |
| 3 | Acer probe: 2 or 3 URLs, once, 2 s apart, honest client name; record timeout, block or page (ask VR first) | **yes** | no | 0.5 |
| 4 | D57 (types, prompt p5, scorer, tests, answer key for 4 dev and 5 test products from their pages), D60, D61 | no | no | 2.5 to 3 |
| 5 | Screen size and color fixes, then open definitions Q1 to Q7, one at a time, each built right after VR decides | no | no | 2.5 to 3.5 |
| 6 | Name matching (Q8), then break-it against the sibling pages | no | no | 1.5 to 2 |
| 7 | Replay: measure the code-only fixes on saved answers | no | no (replay) | 0.25 |
| 8 | ONE 4B dev rerun (text and page tier, prompt p5), about 20 minutes of machine time | no | **yes** | 0.5 |
| 9 | Score dev, error analysis of new wrong values, wrong-product check, break-it on newly matched products; optional #10 check (10 conflicts) | no | no | 1 to 1.5 |
| **Part 2** | | | | |
| 10 | Decide Q11 (retailers) and the stop rule from section 1b with VR | no | no | 0.25 |
| 11 | URL search: dev (about 16 products) and test (about 30), plus Acer if allowed; fetch once, 2 s apart; identity check on each new page; new sibling pages as distractors where a new page has a close sibling (ask VR first) | **yes** | no | 3 to 5 |
| 12 | Model-scoped extraction for several-models pages and family manuals (Q9, Q10): find the part of the page that names our model, send only that part; build, then break-it with a sibling | no | **yes** (small runs) | 3 to 4.5 |
| 13 | 4B dev run on the newly matched pages only; score dev; wrong-product check; break-it | no | **yes** | 0.5 to 1 |
| 14 | Test: full 4B run, scored once; compare with the Phase 3 and Phase 4 test numbers | no | **yes** | 0.5 to 1 |
| 15 | Write-up (`docs/phase4b-results.md` or a section in the Phase 4 results), decisions and assumptions updated, VR's 2-minute story (rule 13) | no | no | 1 to 1.5 |
| | **Part 1 total** | | | **about 9.5 to 12** |
| | **Part 2 total** | | | **about 8.5 to 13** |
| | **Phase 4b total** | | | **about 18 to 25** |

Part 1 runs a little over the 7 to 10 hours first estimated, mostly because the definitions each need a decision and the D57 answer-key check reads 9 pages. Measured pace so far is about 10 hours per phase, so 4b is about two phases' worth.

**If time runs short, cut in this order:** first the URL search depth on test (search dev fully, test only by brand pattern), then the HP host search, then family manuals (keep several-models pages). Keep model-scoped extraction: it is the one step that teaches a new concept (chunking, the core of RAG), while the URL search is mostly manual work.

### Fundamentals block (rule 6)
- **Read (20 minutes):** one short article on chunking for retrieval: how a long document is split into pieces and only the relevant pieces go to the model. This is what step 12 does.
- **Toy 1, name matching (step 6):** a list of about 15 name pairs from our library (our name vs page name). VR predicts "same product or not" for each before any rule is written; then the rules are checked against VR's calls.
- **Toy 2, chunking (step 12):** plain Python on one saved family manual: split it by page or heading, keep the pieces that name our model, count tokens before and after. No model call.

---

## 4. Proposed done criteria for 4b

1. **Page share on dev measured** after Part 1 and after Part 2, with every row of the kickoff table given an outcome: fixed, off-limits, or parked with a reason. Proposed floor for "4b moved the bottleneck": at least 48 dev products with a usable page (from 38). Below that, the stop rule applies and the write-up says why.
2. **Coverage on dev** reported overall and split by page vs no page. Expected about +5 to +10 points overall (47.2% to about 52 to 57%). Not a target; a check that the lever worked.
3. **Hallucination on dev** at most 1.5% overall (now 1.0%), and no single field above 3%. **Accuracy on dev** within 3 points of 97.9%.
4. **Wrong-product matches: 0** on dev and test, and break-it rerun on every matched product (old and new): 0 fields filled from another product's page.
5. **Test scored once**, at the end, with the same table as above, compared with the Phase 3 and Phase 4 test numbers (page share 34, coverage 41.3%, accuracy 93.0%, hallucination 1.2%, 63 to review). Confidence levels still in order: high above medium above low.
6. **Products to review** reported on dev and test, with the reason for any rise.
7. **Every rule change logged** in `docs/decisions.md`, assumptions #3, #10, #12, #29 and the new #31 to #33 updated, VR's prediction recorded before each meaningful run (rule 3), short write-up and the 2-minute story.

---

## 5. Open definition questions for VR

Asked one at a time, when that field or step is built (rule 1). Each one stands on its own.

**Q0 (ordering, before building). Acer probe first, or after the dev rerun?**
- *Choice:* run the 30-minute Acer probe now, before building, or keep it at the start of the network part.
- *Why it matters:* Acer is the biggest lever (20 dev, 12 test products, up to 9.5 coverage points). If Acer blocks bots on purpose, it is off-limits and Part 2 is worth much less.
- *Options:* (a) probe first: we know early whether Part 2 earns its hours; (b) keep the agreed order: nothing changes except we learn this a day later.
- *Claude's pick:* (a). It is small, and it is the "what would make this pointless" check.

**Q1 (resolution). What does "Ultrawide 4K" mean?**
- *Choice:* sellers write "Ultrawide 4K" for different screens. The Nilox in test says "ULTRAWIDE 4K" in its title and is 3440 x 1440. Today the word "4K" alone maps to 3840 x 2160, so this title gives a wrong value.
- *Why it matters:* a name that maps to the wrong pixels is a confident wrong value, the worst kind.
- *Options:* (a) "ultrawide" next to "4K" blocks the 4K mapping: no value from the name, blank; (b) map "Ultrawide 4K" to 3440 x 1440; (c) map it to another ultrawide resolution.
- *Claude's pick:* (a). The phrase is used for several resolutions, so the name is not a number; pixel numbers from a page still win.

**Q2 (refresh rate). A page that states another model's refresh rate once.**
- *Choice:* in the 2026-12-08 break-it, a line "Refresh Rate 144Hz" from a sibling, placed next to the real "75Hz", still got through as high confidence. The cross-field check (D45) can't see it because the line names no resolution.
- *Why it matters:* it is a wrong value published with high confidence. It was found with a planted line, not yet on a real page.
- *Options:* (a) accept it as a known risk, logged; (b) a page that states two different refresh rates for the field lowers the value to medium (goes to the review sample); (c) leave it to model-scoped extraction (step 12).
- *Claude's pick:* measure first by replay: count dev page products that state two different rates (many pages legitimately list a lower rate for HDMI). If few, (b); if many, (a), because (b) would send good products to review.

**Q3 (color). Two-tone and multi-color products.**
- *Choice:* what goes into color when the product names more than one: Philips "Black/Blue tint" (answer key: black), a Philips cabinet with a black front and white rear (today rejected).
- *Why it matters:* the color field is one value. Today these are rejected, so the field stays empty even when the page is clear.
- *Options:* (a) the first color named, ignoring tint words; (b) the front or main color, which needs the page to say which is which; (c) a "multi" value; (d) blank and flagged, as today.
- *Claude's pick:* (a). It matches how Icecat stored the cases we have seen and is easy to check in code. (b) is closer to what a shopper sees but most pages don't say which part is which.

**Q4 (ports). Does a mini DisplayPort count as DP?**
- *Choice:* the Philips 436M6VBPAB page lists "DisplayPort 1.4 x 1, mini DisplayPort 1.4 x 1". VR's hand-check counted 2; the answer key says 1.
- *Why it matters:* it decides the DP count and whether the key needs a correction for this and similar products.
- *Options:* (a) count it as DP; (b) its own type; (c) ignore it.
- *Claude's pick:* (a). D57's test is "how many computers can I plug in", and a mini DP is a video input like a DP. Correct the key where a page shows it.

**Q5 (ports). Does a Thunderbolt port also count as DP?**
- *Choice:* the p4 prompt already makes Thunderbolt its own type, "not also USB-C or DP". The design list asks whether it should count as DisplayPort too, since it carries a DisplayPort signal.
- *Why it matters:* counting it in two places inflates DP; not counting it can make DP look lower than what a laptop user can connect.
- *Options:* (a) keep today's rule: Thunderbolt only; (b) Thunderbolt and also DP.
- *Claude's pick:* (a). It is already built, matches how Icecat stores it, and one socket should be counted once.

**Q6 (ports). USB-C with no stated direction.**
- *Choice:* the ViewSonic VG2757V-2K datasheet says "USB Type C 2" with no up or down. One is probably the 90 W laptop port (upstream), so the downstream count is probably 1, but the page does not say so.
- *Why it matters:* USB-C counts downstream ports only (p4); a page that doesn't say which way a port goes forces a guess.
- *Options:* (a) count all as downstream; (b) unclear: blank and flagged (VR's hand-check call, 2026-12-14); (c) subtract one when the page mentions a laptop or power-delivery port.
- *Claude's pick:* (b). It follows D32 ("unclear = blank and flagged"); (c) is a guess written as a rule.

**Q7 (all fields). Quotes from non-English pages.**
- *Choice:* some saved pages are in Chinese, German, Danish or Estonian. Several right values from them were blocked (for example "19 吋" for screen size).
- *Why it matters:* it decides whether these pages count as usable pages at all, and it is assumption #3.
- *Options:* (a) allow any field when the number and unit are clear; (b) English pages only: a non-English page counts as no page; (c) allow number fields (size, resolution, refresh rate, dimensions, port counts) but not color or panel type, which need translation.
- *Claude's pick:* (c). Numbers and units read the same in any language; translating "schwarz" to black is outside knowledge the quote check can't verify.

**Q8 (matching). Which name differences still mean the same product?**
- *Choice:* the strict rule (D29, D34) says a different suffix is not a match. Cases that fail today: iiyama B2409HDS family page vs our -W1, Philips 241B4LPCB vs page 241B4LPC, Samsung "L" prefix (LS27R652FDU vs S27R652FDU) and support pages with a marketing name, EIZO "-BK" color suffix.
- *Why it matters:* about 3 dev and 6 test products. Loosening is the one change that can create a wrong-product match, which must stay 0.
- *Options:* (a) keep strict: these stay "not found" or go to review; (b) a short list of brand-wide name patterns in the category settings (Samsung "L" prefix, a color suffix such as EIZO "-BK"), each with evidence, where a variant match fills every field except color; (c) a general rule such as "ignore one trailing letter".
- *Claude's pick:* (b). D34's principle is "a handful of general rules, no one-off code"; brand-wide conventions are general within a brand and live in settings, not code. (c) is too loose (the iiyama -B6 and -W6 siblings sit in our library). Each pattern must pass break-it before it is used.

**Q9 (several models on one page). Fill from the row or column that names our model?**
- *Choice:* D35 sends every several-models page to review. Step 12 would instead read only the values for our model.
- *Why it matters:* about 4 dev and 4 test products; it is also where a real quote can belong to the wrong model (#16).
- *Options:* (a) keep D35: review; (b) model-scoped: tell the model which model to read, and keep a value only if its quote sits in a row, column or section that names our model; anything else is unclear; (c) fill only the fields all models share (rejected in D35: needs fragile table reading).
- *Claude's pick:* (b), with a break-it on every such page (swap in a sibling's name: nothing may be filled).

**Q10 (family manuals). Accept a manual that names our model after page 1?**
- *Choice:* D31 requires our model name in the page title or, for a PDF, on its first page. Family manuals (BenQ, EIZO, HP) name the family first and our model only in the spec table later. Many are also longer than the 8,192-token limit.
- *Why it matters:* about 5 dev and 5 test products; it loosens an identity rule, so the wrong-product risk goes up.
- *Options:* (a) keep D31; (b) accept a manual when our full model name appears in its spec section, and send only that section to the model (chunking); (c) accept it and raise the token limit to fit whole manuals.
- *Claude's pick:* (b). It keeps the identity check strict (full name, whole code) and solves the length problem the same way RAG does; (c) slows every call and still sends sibling rows.

**Q11 (before the URL search). Retailer pages as a second source: in or out?**
- *Choice:* open since Phase 1. VR's hand-check found right values on retailer pages for some blocked products.
- *Why it matters:* retailers often copy Icecat, which is our answer key. Using them could raise the score without the pipeline getting better (leakage, #9).
- *Options:* (a) out, manufacturer only (D29); (b) in, as a lower-trust source that can only fill medium or low; (c) in for review only: shown to the reviewer, never fills a field.
- *Claude's pick:* (a). The leak would make the numbers mean nothing; a real catalog team would face the same choice.

**Small confirmations (yes or no, in step 5, no long question needed):** the four screen size fixes (with the 100-inch limit above instead of 60) and the two color fixes.

---

## 6. Estimate summary

| Part | Hours |
|---|---|
| Part 1: cheap fixes, definitions, name matching, Acer probe, one dev rerun | about 9.5 to 12 |
| Part 2: URL search, model-scoped extraction, dev run, test once, write-up | about 8.5 to 13 |
| **Phase 4b** | **about 18 to 25** |

Network steps (3 and 11) and model runs (8, 12, 13, 14) are announced first and need VR's OK each time. One model at a time on the 16 GB Mac.
