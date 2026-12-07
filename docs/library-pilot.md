# Reference library pilot (Phase 2)

Date: 2026-12-06. 10 dev monitors, one per top-10 brand (fixed seed 42). Goal: learn what building the reference library really takes before designing the full fetch.

**Method:** Claude found each manufacturer page by web search (restricted to the brand's own domain). Then plain code (`enrichment/library_pilot.py`) downloaded each URL once, with an honest client name and no browser, and saved it to `data/library/` (local only). URLs are in `data/library_pilot_urls.csv`.

## Result

| Brand | What we found | Fetch by code | Usable text now |
|---|---|---|---|
| iiyama | product page | OK | **Yes**: part code on page, specs in text |
| Philips | spec sheet PDF | OK | Needs PDF text extraction |
| Dell | spec sheet PDF | OK | Needs PDF text extraction |
| BenQ | user manual PDF only (no spec page found) | OK | Needs PDF text extraction; old manual, may cover a model family |
| Lenovo | PSREF spec page | OK, but empty shell | No: specs are drawn by JavaScript after load. PSREF also has a PDF spec sheet. |
| Samsung | product page (German site) | OK | No: no model code and almost no specs in the HTML; likely JavaScript |
| HP | QuickSpecs PDF | Failed: certificate error in our Python | Fixable (curl reaches it, so it's our certificate setup, not a block) |
| Acer | product page for the exact part code | Timed out | No |
| LG | product page | Blocked (403) | No |
| MSI | spec page | Blocked (403) | No |

**Found:** 10 of 10 by search. **Fetched:** 6 of 10 by plain code. **Usable text without more work:** 1 of 10.

## What we learned
1. **Search is the easy part.** Every product had a manufacturer page or document.
2. **Plain-code fetching is unreliable:** 3 sites block or stall (LG, MSI, Acer), 2 pages are JavaScript shells (Lenovo, Samsung). We will not disguise the client to get past blocks.
3. **PDFs fetch reliably** (3 of 3 from download servers) and are often the best spec source. PDF text extraction is needed (a library such as `pypdf`; not installed yet).
4. **The input's model_number is often a part code, not the model name.** UM.JXXEE.X02 (Acer), 62CFGAT1UK (Lenovo), 9TY83AA (HP), 9H.LCGLB.QPL (BenQ), YVNNX (Dell). Manufacturer pages often show only the model name (U2717D). So the strict tier's "exact model number" must decide which identifier counts: part code, model name from the title, or either.
5. **Regional pages differ** (language, part-code suffix such as LS27R652FDUXEN vs LS27R652FDUXXU, specs that vary by market).

## Questions for VR (answered 2026-12-06, see decisions: model name is the key; option c)
- Strict match identity: does a page count as an exact match if it shows the **model name** (U2717D) but not the input's **part code** (YVNNX)?
- Blocked and JavaScript pages: (a) save them by hand in a browser for the 200 golden products (fine for learning, doesn't scale); (b) add a headless browser tool (more moving parts); (c) prefer PDF spec sheets and accept "not found" for the rest.

## Pilot v2 (same day, after the decisions)
Changes: Lenovo switched to its PDF spec sheet; PDF text read with `pypdf`; pages fetched once and reused; identity check per the new rule (model name from the title must be in the page's title or main heading, or a PDF's first page).

| Brand | Fetch | Model name in head | Part code anywhere | Exact match? |
|---|---|---|---|---|
| Philips | saved PDF | yes (228C3LSB) | yes | **Yes** |
| Lenovo | PDF, now OK | yes (E24q-20) | no | **Yes** |
| iiyama | saved HTML | yes (XUB2292HSU-W6) | yes | **Yes** |
| Dell | saved PDF | yes (U2717D) | no | **Yes** |
| BenQ | saved PDF (user manual) | no, only in the body | no | No: a manual for a model family, correctly not matched |
| Samsung | saved HTML | no | no | No: JavaScript shell |
| Acer, LG, MSI | blocked or timed out | | | Not found |
| HP | certificate error | | | Not found (fixable on our side) |

**Exact matches: 4 of 10.** The part code appeared on only 2 of the 4 matched pages, which confirms the model-name decision. Rough coverage ceiling for the strict tier: about 40% of products, before any fuzzy suggestions.

## End to end on the 4 exact matches (dev-page-a)
Built: `enrichment/library.py` (saved page text and the identity check), `enrichment/page_tier.py` (page-only model call through the Phase 1 checks, then merge with the Phase 1 text answers: page wins, disagreement = `conflict`). Prompt p3 unchanged except that the page is added as a "Manufacturer page" section (`p3-page`). 13 new code tests, 62 in total.

Scored on the same 4 products (33 scored units), text only (dev-p3-fix1) vs text plus page:

| | Text only | Text + page |
|---|---|---|
| Coverage | 32.3% | **77.8%** |
| Hallucination | 0.0% | **4.5%** (2 wrong values) |
| Accuracy | 100% | 85.0% |
| Rejected | 5.6% | 10.8% |
| Model time per product | | 13 to 24 s (pages are long) |

Biggest gains: refresh rate, resolution, panel type all 100% covered; ports 0% to 56%; color 0% to 67%. No conflicts: where both sources answered, they agreed.

**The 2 wrong values, both with a real quote:**
1. **Philips dimensions:** the page lists both sizes; the model took "Product with stand (mm): 528 x 410 x 184". Checks can't see this: the value really is in the quote. Possible code guard: reject a dimensions quote that says "with stand" (and not "without").
2. **Dell USB-A 5:** quote "5 x USB 3.0 ports (1 upstream, 4 downstream)". The upstream port is USB-B (to the computer), so USB-A is 4. A definition gap: USB-A should count downstream ports only.

**Rejected, correctly or nearly:** Dell and Lenovo dimensions (the model quoted with-stand rows; the checks caught it), iiyama screen size ("Diagonal 21.5", unit only in the table heading, so the value check refused it), Philips color (two-tone: black front, white rear).

**Caveat:** 4 products, 33 units. Each wrong value moves hallucination by 3 points. This shows the mechanics and the failure types, not reliable rates.

## After the guards (dev-page-b, replay of the same page answers)
VR's rules: dimensions without stand only, USB-A downstream only, unclear = blank and flagged (see decisions).

| On the 4 matched products | dev-page-a | dev-page-b |
|---|---|---|
| Hallucination | 4.5% | **0%** |
| Coverage | 77.8% | 73.3% |
| Rejected (flagged) | 10.8% | 19.4% |

Both wrong values are now rejected and flagged. Dimensions coverage is 0%: the model never picked a row that clearly says "without stand", even though Philips has one. A prompt change could steer it (later). Phase 1 dev and test replays: no change.

## Scaling to 100 dev products (2026-12-07)
URLs: `data/library_urls.csv` (100 dev products plus 22 sibling distractors). Fetch result per row: `data/library_status.csv`. Script: `enrichment/library_fetch.py` (fetch once, 2 s apart, blocked sites never asked twice).

**Library (100 dev products):** 52 found, 32 blocked (Acer 17 timeouts, LG 7 x 403, Fujitsu 3 x 401, others), 16 not found (JavaScript pages, manuals without specs, HP certificate chain, 2 with no page anywhere). Distractors: 12 of 22 found. About 35 URLs were built from brand patterns (Lenovo PSREF, iiyama, Fujitsu, Acer part code) instead of searched; 7 wrong URLs were corrected and refetched.

**Matching:** lookup by ID: 43 exact matches. Library search (whole-code match, decisions 2026-12-07): 42 match their own page, 1 ambiguous (Dell S2721D: both user guides cover S2721D and S2721DS, goes to review), **0 matched another product's page**.

**Runs:** `dev-page-c` (lookup by ID, real model calls) and `dev-page-d` (library search, replay of the same answers; no page differed, so no new calls).

| Dev, 100 products | Text only (dev-p3-fix2) | Text + page (dev-page-c = dev-page-d) |
|---|---|---|
| Coverage | 31.2% | **48.7%** |
| Hallucination | 0.9% | **2.3%** |
| Accuracy | 96.0% | 92.5% |
| Rejected (flagged) | 5.9% | 9.7% |

Per field coverage: screen size 28 to 48%, refresh rate 35 to 60%, resolution 41 to 58%, color 7 to 26%, panel 33 to 56%, ports 4 to 30%, dimensions 0 to 13%.

**15 new wrong values, sorted by cause:**
- **Code (normalizer), 4:** inches read as cm (ViewSonic "Without Stand (in.): 24.2 x 14.6 x 2.7"); decimal comma (Philips "23,8"" read as 2.0); size taken from the cm figure, giving near misses (MSI "27" (69cm)" to 27.2, EIZO "684 mm diagonal" to 26.8).
- **Dimensions guard too loose, 2:** Lenovo PSREF quotes list "Lowest/Highest Position" rows (with stand) in W x D x H order; the long quote passed the without-stand check.
- **Wrong product inside the right page, 2 (one product):** HP LE2002x user guide covers four models; the model took the LE1902x line (18.5", 1366x768). The match was correct, the values belong to a sibling. The rule "a page covering several variants does not fill variant fields" (decisions 2026-12-06) is not built yet.
- **Model misread, 1:** Lenovo T2224z "(2) detachable DisplayPort cable" read as 2 DP ports.
- **Page vs answer key, 6 (likely Icecat or definition, needs a hand check):** iiyama XUB2493HSU 75 Hz (key 60), ViewSonic VG2757V USB-C 2 / USB-A 3 (key 1/1), EIZO USB-A 2 (key 3) and color "Gray, Black" (key black, the parked multi-color rule), Lenovo T24v-30 USB-A 3 (key 4).

**Page errors, 6, not flagged for review (a gap):** 5 pages too long for the 8,192-token context (Dell user guides, BenQ manual, HP guide), 1 timeout (Samsung). Chunking is not built.

## Fixes after the error analysis (2026-12-07, `dev-page-e`, `dev-page-f`)
Decisions 2026-12-07 (VR): spec-sheet inch size, decimal comma, unit taken from the quote, stand positions count as with-stand, pages that list several models fill nothing and go to review, page errors go to review. All replayed from the saved `dev-page-c` answers (no new model calls).

The screen size rule also changes how the answer key reads Icecat (inch value instead of cm converted; one product moves from 21.5 to 21.4), so all runs were rescored with the new code:

| Dev, 100 products | Text only (dev-p3-fix2) | Page, before fixes (dev-page-d) | Page, after fixes (dev-page-e) |
|---|---|---|---|
| Coverage | 31.2% | 48.7% | **47.7%** |
| Hallucination | 1.0% | 2.4% | **1.3%** |
| Accuracy | 95.5% | 92.2% | **97.0%** |
| Rejected (flagged) | 5.9% | 9.7% | 10.0% |

- Dimensions: hallucination 3.6% to 0%, coverage 13.1% to 10.7%. Screen size: hallucination 7.1% to 3.0%.
- Several-models rule: 4 products (HP LE2002x, HP v185ws, Dell S2719DGF, Lenovo T2224z; the last is a false alarm, two regional part numbers of one model).
- Remaining screen size misses are text-only answers that give the box size ("24"" vs Icecat 23.8; "45-inch" vs 44.5), plus 21.5 vs 21.4.
- Products flagged for review: 68 to 71 (73 with the fuzzy tier).
- A replay bug was found and fixed: a saved row with a page error holds the text answer, so replaying it as a page answer hid the error. Replay now repeats the saved page error.

## Fuzzy tier (2026-12-07, `dev-page-f`)
`enrichment/fuzzy.py`: for products the strict tier could not match, embed the product title (`nomic-embed-text`, "search_query:") and every usable page head (first 300 characters, "search_document:"), cosine similarity in numpy. Best page at or above 0.70 = "possible match", review only, never fills fields.

- Dev: **5 suggestions, 2 right (40% precision)**. Right: Ernitec 65" (0.89), iiyama B2409HDS (0.70). Wrong: Philips 241B4LPCB to 275C5QHAB (0.83), Fujitsu L22T-7 to its sibling E24T-7 (0.77), Dahua LM40 to its sibling LM27 (0.70).
- Of 9 unmatched dev products whose own page is in the library, only 3 rank their own page first. Two of the three wrong suggestions are siblings: embeddings find pages that look **similar**, and siblings look most similar. This is why fuzzy matches never fill fields.
- Threshold 0.70 was picked on dev (at 0.80: 2 suggestions, 1 right; at 0.65: 9, 3 right). Scores from this model sit in a narrow band (0.52 to 0.89), so the threshold is fragile.

## Break-it on the real library (2026-12-07)
`enrichment/break_it.py`: for every dev product the strict tier matches (38), remove its own page and search again (strict and fuzzy). Result: **21 not found, 17 review (fuzzy possible match), 0 filled from another page.** Done criterion 6 met.
