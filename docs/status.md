# Status

**Current phase:** 0 (Setup, spec, scope, dataset, golden set)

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
- [ ] Open before scoring: map Acer "WVA" panel type; compare screen size in cm when both sides have it; Dell S2719DGF 60 Hz looks like an Icecat error (hand-check)
- [ ] Scorer code
- [ ] About 10 code tests (normalization, evidence check)
- [ ] Dummy baseline through the scorer

## Not started
- Ollama is installed but not running. No models downloaded yet.
- No GitHub repo yet. It will be public; personal files are gitignored.
