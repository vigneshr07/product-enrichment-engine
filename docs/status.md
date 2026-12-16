# Status

Where the project stands, phase by phase. The day-to-day next step is in `docs/now.md`; design choices are in `docs/decisions.md`. Older handoff notes and checklists were removed in the 2026-12-15 cleanup; they are in git history.

**Current:** Phase 4b signed off 2026-12-15. Repo cleanup done the same day. Review of Phases 0 to 4b done the same day (`review-phases-0-to-4b.md`, D78 to D81). Next: Phase 5, validation on 30 real products in 3 other categories (D79, `phase5-plan.md`). Hardening moved to Phase 6.

## Phases

| Phase | What it built | Signed off | Test result (scored once) | Write-up |
|---|---|---|---|---|
| 0 | Spec, golden set (200 monitors from Open Icecat, 100 dev / 100 test), scorer | before Phase 1 | Dummy baseline: 0% coverage | `requirements.md` |
| 1 | Extraction from product text alone (local 4B model) | 2026-12-02 | Baseline numbers in the write-up | `phase1-baseline.md`, `phase1-extraction-design.md`, `hand-check.md` |
| 2 | Manufacturer page library, strict and fuzzy matching, break-it | 2026-12-07 | Coverage 30.5% -> 42.3%, accuracy 90.4%, 0 wrong-product matches | `phase2-results.md`, `library-pilot.md` |
| 3 | Confidence levels, calibration, review rule | 2026-12-08 | High 98.7%, medium 92.2%, low 84.6% right | `phase3-results.md` |
| 4 | Model benchmark, Promptfoo toy, LLM judge | 2026-12-14 | 4 models tie; 4B stays (D58); accuracy 93.0%, coverage 41.4% | `phase4-results.md` |
| 4b | Web search for pages, page checks, page tier | 2026-12-15 | Accuracy 94.4%, coverage 61.9%; 1 wrong-product page of 92 | `phase4b-plan.md`, `phase4b-results.md` |

**Doc rule (VR, 2026-12-15):** each phase gets one plan (at the start) and one results doc (at the end). Everything else is shared: `decisions.md`, `assumptions.md`, `requirements.md`, `functional-spec.md`.

## Carry-overs (rule 10b)
Reviewed 2026-12-15. None blocks Phase 5 (validation). Long pages, rejection counts and the replay marker wait for Phase 6; the rest keep their note.
- **Backup (VR):** the golden answers, saved pages and runs (about 690 MB in `data/`) are not in git, and Time Machine has no disk set up on this Mac.
- **D78 not measured on dev:** the fixes change confidence levels and may change how many products go to review. A replay (no model calls) after VR's prediction.
- **A fresh test set** is needed before any new score is quoted: rules were written from test mistakes since Phase 2 (review F3).
- **Page too long for the model:** pages over the 8,192-token context fail and the product falls back to text (test 7 products, dev 3). Pages are sent whole; no trimming or chunking. Found 2026-12-15.
- **Rejections leave no reason:** fixed 2026-12-15 (D78), each field has a `<field>_reason` column; the counts per reason in a run report are still to build. Dimensions are rejected for about 45% of products on both sets (D77 follow-up).
- **Dev field misses (D77):** color 4.1% and refresh rate 3.5% wrong values, above the 3% field cap.
- **Replay marker repeats:** each replay adds another "replayed:" to a saved page error ("replayed: replayed: ..."). Cosmetic.
- **4b page audit as a script:** the 2026-12-15 audit (part code or barcode on the page, the rest read by hand) was a one-off; `break_it.py` covers only the library.
- **D57 (parked):** DisplayPort and HDMI outputs as their own port types.
- **Definitions still open:** mini DisplayPort, Thunderbolt and USB-C direction (with D57); quotes from non-English pages (assumption #3).
- **Answer key:** hand-check the other 70 dev products before Phase 8; suspected key errors seen on test (Fujitsu P24-8 WE color, HP 727pk color).
- **CLAUDE.md tune-up (VR, 2026-12-16, at the Phase 5 end):** drop lines that repeat the global file, move dated history notes to the learning log, update the models and setup sections (Tavily, no hosted model used), add Phase 4b to the phase table; keep rule numbers. The memory-docs triggers were added the same day.
- **Housekeeping:** remove the unused `qwen3:4b` Thinking model (2.5 GB)? HP datasheet server certificate (D69). A tally of prediction labels (sure, think so, guessing) vs results.

## Tools in use
- Models (Ollama, local): `qwen3:4b-instruct-2507-q4_K_M` (pipeline), `qwen3:8b-q4_K_M` and `gemma3:12b` (Phase 4 benchmark), `qwen3:4b` (Thinking, Phase 4), `nomic-embed-text` (embeddings). Start Ollama before runs.
- Web search: Tavily (free tier, 1,000 credits a month; key in `.env`, never printed).
- Python with uv; libraries numpy and pypdf. Tests: `uv run python -m unittest discover -s tests -q`.
- Repo: `github.com/vigneshr07/product-enrichment-engine` (private).
