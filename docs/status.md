# Status

**Current phase:** 3 (confidence scoring and calibration), started 2026-12-07. Three coarse levels (decisions 2026-12-07). VR's level rules are built and measured on dev: high 99.7% right (287 values), medium 94.5% (73), low 83.3% (24). Step 4 done 2026-12-08 (decisions): low always to review, medium sampled 20%, high published with the random 10%; a rejected field sends the product to review only with 3 or more rejected or alongside a medium or low value. Dev review 60 of 100; 8 of 9 wrong dev values land in review (the one published is iiyama 75 vs 60 Hz, likely Icecat). Next: VR does the readings (scikit-learn "Probability calibration", optional Guo et al. 2017, ECE video) and the calibration toy; then break-it (most confidently wrong values), test once, write-up.

**Phase 3 break-it (2026-12-08):**
- Sibling line pasted into a real page (VR predicted a wrong value would get through): it did not. 6 local model runs on Lenovo E24q-20 and Philips 27M1N3500LS, a sibling's "1920 x 1080 at 144/240 Hz" line in the middle or at the top, with or without the sibling's model name: the model kept the real values every time (high, published, right). Both pages state the real values 2 to 9 times, so one stray line loses. Not yet tried: a page that states the value only once (the MSI datasheet case, caught by the aspect-ratio guard). Script: scratchpad only, not kept.
- Harder case, pages that state the value once (Dell U2717D "Maximum resolution QHD 2560 x 1440 @ 60Hz"; Lenovo E24q-20 "Resolution 2560 x 1440", "Refresh Rate 75Hz"), with a sibling row in the same format and the same 16:9 shape ("FHD 1920 x 1080 @ 144Hz") right before or after: **3 of 4 runs got a wrong value through.** Dell before and after: refresh 144 (truth 60), high, published. Lenovo after: refresh 144 (truth 75), high, published. Lenovo before: resolution 1920x1080, but the seller text disagreed, so conflict, medium, and review (caught by the rejected-plus-medium rule). Resolution held in 3 of 4; refresh fell in 3 of 4, likely because the prompt asks for the highest refresh rate. The aspect-ratio guard can't help (same shape). Candidate fixes for VR to decide: (a) cross-field check, the refresh quote names a resolution that is not the chosen one ("1920 x 1080 @ 144Hz" vs 2560x1440); (b) a page stating two different values for one field lowers the level or sends to review. Script: scratchpad only.
- Fix built (decisions 2026-12-08, cross-field check): Dell before and after now caught; Lenovo after still gets through ("Refresh Rate 144Hz" names no resolution). Dev unchanged.
- One rejected field plus all high (VR predicted it gets published): yes. 16 of the 40 published dev products have 1 or 2 rejected fields; the only wrong value among them is iiyama refresh 75 vs 60 (likely Icecat).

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

**Read first in a new session:** `docs/phase2-results.md`, then the handoff note below (written 2026-12-06, still accurate on design; numbers superseded by the results file).
## Handoff note (end of session 2026-12-06): read this first in a new session

**Read order:** `CLAUDE.md` (working rules), this file, `docs/decisions.md` (newest entries at the top; everything from 2026-12-06 is Phase 2), `docs/library-pilot.md` (pilot findings and scores), `docs/learning-log.md` (local only), then `docs/extraction-spec.md` and `docs/spec.md` for field definitions.

**Where Phase 2 stands**
- Fundamentals done: VR watched transformers, attention, embeddings, RAG failures and explained them back. Two toys: `toys/embedding_toy.py` (hand-made vectors, VR added a "brand" number) and `toys/embedding_real.py` (nomic-embed-text). Lesson that drives the design: embeddings rank a sibling model almost as high as the right one and treat model numbers as nothing special.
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

**Working agreements in force**
- VR designs core logic in plain English, Claude builds and points out holes first; explain each file; predict before running (VR may say "just run it"); suggest break-it tests; small hands-on changes for VR.
- Commit automatically and just inform VR; push to GitHub about every 2 hours (last push 2026-12-06 20:26, commit `841740b`; later commits are local until the next push). Private files (see `CLAUDE.md`) are never committed or pushed for any reason; no personal details in public files.
- Ask before installs, network use, deletes, accounts. Report every command run, in plain words. Plain language, no em dashes, explain jargon once.
- VR often talks through a voice call; transcripts can contain misheard words or background audio (ignore audio that isn't VR talking about the project).
- Models: Ollama `qwen3:4b-instruct-2507-q4_K_M` (pipeline), `qwen3:4b` (Thinking, Phase 4), `nomic-embed-text` (embeddings). Start Ollama before runs. Libraries: numpy, pypdf.

## Done
- Tools installed: Homebrew, git, GitHub CLI (logged in), Python 3.13, SQLite, uv 0.13.10, Ollama 0.40.18
- git identity set: name VR, GitHub noreply email
- Repo on GitHub, private for now: `github.com/vigneshr07/enrichment-rebuild` (2026-12-01)
- Notes files created: decisions, status (plus local-only personal notes)

## Phase 0 progress
- [x] Golden set explanation (explained back correctly)
- [x] Dataset: Open Icecat
- [x] Fundamentals: read "Your AI Product Needs Evals" (Hamel Husain)
- [x] Toy golden set: 10 monitors by hand in a spreadsheet (lessons in decisions: conflict rule)
- [x] Create free Open Icecat account
- [x] Pick category and fields: monitors, 8 fields (see decisions)
- [x] Fetch a few sample monitors from Icecat and confirm the 8 fields exist (4 of 5 found; all 8 fields present)
- [x] Spec and done criteria (spec v2 agreed, `docs/spec.md`)
- [x] Build golden set: 200 monitors (26 brands), plain seller-style input, 100 dev / 100 test, frozen in `data/golden/ids.csv`
- [x] Scoring decisions: WVA maps to other, TFT skipped; screen size from cm; corrections file for answer key fixes
- [x] Scorer code (`enrichment/score.py`)
- [x] Code tests: 22 passing (`uv run python -m unittest discover tests`)
- [x] Dummy baseline through the scorer: 0% coverage, 0% hallucination, accuracy undefined (dev set)

## Phase 1 progress
1. [x] VR: watched 3Blue1Brown LLMs + Transformers (high level) and an Ollama beginner video
2. [x] VR: Ollama running, models pulled. Phase 1 model: `qwen3:4b-instruct-2507-q4_K_M` (see decisions)
3. [x] Toy version: 2 dev monitors by hand (iiyama: 4 filled, 1 near miss, 0 inventions; Dell: empty description, brand only, no memory leak)
4. [ ] VR designs the extraction logic in plain English; Claude builds it. Design done 2026-12-02 (`docs/extraction-spec.md`); build not started.
5. [x] Agree Phase 1 done criteria (2026-12-02, see below)
6. [x] Build the one-call pipeline per `docs/extraction-spec.md` (2026-12-02). Files: `prompt.py`, `llm.py`, `checks.py`, `extract.py`, `run.py` (`decode.py` later dropped). 51 tests passing. VR asked to finish the build first and do the explain-back for all files afterwards.
7. [x] First full dev runs: dev-p1-a (found check bugs), dev-p1-b (clean run, 13 min, about 8 s per product), dev-p1-c (dev-p1-b's answers replayed with the panel fixes). Outputs in `data/runs/` (local only).
8. [x] VR: predicted the dev scores, explain-back on all files. Decoding dropped after the decode.py review; current dev baseline is dev-p1-d: hallucination 1.5%, accuracy 89.6%, coverage 32.0%.
9. [x] Error analysis (12 wrong values sorted into model / text / definition) and prompt p2, with a color-word check. Current dev baseline: **dev-p2-a** (prompt p2): hallucination 1.1%, accuracy 93.8%, coverage 31.1%, flagged 47 of 100.
9b. [-] One-call vs seven-call experiment: moved to Phase 4.
10. [x] Dell answer-key fix (VR), hand-check of 30 dev products (`docs/hand-check.md`, 6 corrections), final prompt p3, test set scored once (`test-p3-a`), baseline write-up (`docs/phase1-baseline.md`).
11. [x] VR reviewed the baseline report and signed off Phase 1 (2026-12-02).

## Start of Phase 2 (to do)
- [x] VR: transformer deep dive and the Phase 2 videos (embeddings, attention, RAG and how it fails), done 2026-12-06. Phase 2 started 2026-12-06. Phase 2 explained on 2026-12-02: strict tier, fuzzy tier, reference library (leakage rule, distractors), wrong-product match rate.
- Open design questions: reference source (manufacturer only or retailers too), when a fuzzy match is good enough, more fields vs never the wrong product.
- Fundamentals block, then agree Phase 2 done criteria.
- First: normalizer fix for "In-Plane-Switching" (found on test), re-scored by replay.
- Parked definition questions for VR: multi-color products (first color vs main color); "Ultrawide 4K" mapping.

## Phase 2 progress
1. [x] VR: videos (transformers, embeddings, attention, RAG failures) and explain-back (2026-12-06)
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
2. Follows `docs/extraction-spec.md`, with code tests for the new parts (value-vs-quote check, decoding, review flags).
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
