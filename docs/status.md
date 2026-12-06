# Status

**Current phase:** 1 complete, signed off by VR (2026-12-02). Next: Phase 2 (outside sources: strict GTIN match, then embeddings and RAG), starting with the fundamentals block. Baseline report: `docs/phase1-baseline.md`. Test set: hallucination 1.2%, accuracy 90.4%, coverage 30.5%.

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
9. [ ] Scale the library to all 200 golden products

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
