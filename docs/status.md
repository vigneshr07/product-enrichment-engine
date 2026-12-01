# Status

**Current phase:** 0 complete (2026-11-28). Next: Phase 1 (v1 extraction with a local Ollama model, baseline score on dev set)

## Done
- Tools installed: Homebrew, git, GitHub CLI (logged in), Python 3.13, SQLite, uv 0.13.10, Ollama 0.40.18
- git identity set: name VR, GitHub noreply email
- Repo created locally (not on GitHub yet)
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

## Phase 1: next session
1. VR: watch 3Blue1Brown "LLMs explained briefly" + Transformers chapter, and one recent Ollama beginner video
2. VR: start Ollama (`ollama serve`), `ollama pull qwen3:4b`, test with `ollama run` (model: Qwen3 4B, so the 8B comparison stays in the same family)
3. Toy version: run the model by hand on 2 dev monitors, compare with the answer key
4. VR designs the extraction logic in plain English; Claude builds it
5. Draft Phase 1 done criteria agreed at the start of the session

## Phase 0 open items carried into Phase 1
- Dell S2719DGF refresh rate (Icecat 60 Hz): check Dell's page, add to `data/golden/corrections.csv`
- Hand-check about 100 products against brand pages before trusting scores

## Not started
- Ollama server runs (`ollama serve`, uses the M2 Pro GPU via Metal). Models downloaded: `qwen3:4b-instruct-2507-q4_K_M` (Phase 1 model) and `qwen3:4b` (Thinking, kept for Phase 4).
- Toy version done (2026-12-01): 2 dev monitors by hand. Next: VR designs the extraction logic in plain English.
- No GitHub repo yet. It will be public; personal files are gitignored.
