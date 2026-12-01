# Status

**Current phase:** 1 in progress (started 2026-12-01): v1 extraction with a local Ollama model, baseline score on dev set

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
4. [ ] VR designs the extraction logic in plain English; Claude builds it. Gaps from the toy: field definitions, fixed output format, what confidence means, no hints in the prompt, model-code decoding (S2719 = 27")
5. [ ] Agree Phase 1 done criteria

## Phase 0 open items carried into Phase 1
- Dell S2719DGF refresh rate (Icecat 60 Hz): check Dell's page, add to `data/golden/corrections.csv`
- Hand-check about 100 products against brand pages before trusting scores

## Environment notes
- Ollama server runs (`ollama serve`, uses the M2 Pro GPU via Metal). Models downloaded: `qwen3:4b-instruct-2507-q4_K_M` (Phase 1 model) and `qwen3:4b` (Thinking, kept for Phase 4).
