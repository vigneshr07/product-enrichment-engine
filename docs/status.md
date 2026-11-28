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
- [ ] Build golden set: about 200 monitors, leakage-free input, dev/test split
- [ ] Scorer code
- [ ] About 10 code tests (normalization, evidence check)
- [ ] Dummy baseline through the scorer

## Not started
- Ollama is installed but not running. No models downloaded yet.
- No GitHub repo yet. It will be public; personal files are gitignored.
