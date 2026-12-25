# Status

Where the project stands. The next step is in `docs/now.md`; why things were decided is in `docs/decisions.md`. Short version, rewritten 2026-12-16; the long one is in git history at `b9291d0`.

**Current:** Phase 5 signed off by VR on 2026-12-16 (D101). Next: Phase 6, the agent version, measured against the fixed pipeline on the 45 fresh products (D99). Then Phase 7 (one command, hardening) and Phase 8 (upload page, API).

## Phases

| Phase | Built | Signed off | Result | Write-up |
|---|---|---|---|---|
| 0 | Spec, golden set (200 Icecat monitors, 100 dev / 100 test), scorer | yes | baseline 0% | `requirements.md` |
| 1 | Extraction from seller text (local 4B model) | 2026-12-02 | test: accuracy 90.9%, coverage 30.5% | `phase1-baseline.md` |
| 2 | Manufacturer page library, strict and fuzzy matching | 2026-12-07 | coverage 42.3%, 0 wrong-product matches | `phase2-results.md` |
| 3 | Confidence levels, calibration, review rule | 2026-12-08 | high 98.7%, medium 92.2%, low 84.6% right | `phase3-results.md` |
| 4 | Model benchmark | 2026-12-14 | 4 models tie; 4B stays (D58) | `phase4-results.md` |
| 4b | Web search for pages, page checks | 2026-12-15 | accuracy 94.4%, coverage 61.9% | `phase4b-results.md` |
| 5 | Validation: 5 other categories, page matcher, 16 fixes | 2026-12-16 | 45 fresh products: accuracy 85%, coverage 50% (target 95%) | `phase5-results.md` |

## Carry-overs (open items)
- **One timeout blocks a site for good (2026-12-25):** `round_b.py` saves a timed-out site as "blocked" and skips it in every later run. John Lewis (1 timeout on NH7) was then never tried for NB4, NB5 and NB9; Dell the same (NM1, then NM8). 8 of 200 downloads in the fresh run timed out. Cost not measured: most skipped John Lewis addresses were listing pages. Fix decided (D107: one retry, then skip for that product only), to build in the shared download tool (D102).
- **A size-less value passes as the asked size (2026-12-25, toy):** the agent took a shop's width with no size named as Size B's. The quote check can't see it. Same family as the wrong-variant reads (D100). Rule decided (D108: hold it, keep looking, else review); built in the toy only.
- **Confidence on new categories (2026-12-16):** high 91%, medium 82%, low 93% on the fresh 45; order does not hold; high trusts the brand page even when it reads the wrong variant. A fix belongs with the variant check (Phase 6 agent or Phase 7).
- **Not rerun with the offline fix (D96):** the D92 before/after and the D93 model comparison.
- **Canary set (proposed 2026-12-16):** a few products from another category, run at every phase end, so monitor-only (or any one-category) habits show up early.
- **Backup:** all commits up to `f6c4d8b` pushed to GitHub main on 2026-12-16 (VR). No Time Machine disk.
- **Long pages in the monitor path:** the page tier still fails on pages over 8,192 tokens; the Phase 5 runner cuts to 16,384. Phase 7.
- **Rejection counts per reason** in a run report; dimensions are rejected for about 45% of monitors. Phase 7.
- **Monitor dev misses (D77):** color 4.1% and refresh rate 3.5% wrong, above the 3% cap.
- **Open definitions:** DisplayPort and HDMI outputs as their own type (D57, parked); USB-C direction (#50); quotes from non-English pages (#3).
- **Answer key:** hand-check the other 70 dev monitors before Phase 8.
- **4b page audit as a script;** the "replayed:" marker repeats (cosmetic).
- **CLAUDE.md tune-up** at the Phase 5 end (drop lines that repeat the global file, update models and setup).
- **Housekeeping:** remove the unused `qwen3:4b` Thinking model (2.5 GB)?

## Tools in use
- Ollama (local): `qwen3:4b-instruct-2507-q4_K_M` (pipeline), `qwen3:8b-q4_K_M` and `gemma3:12b` (benchmarks), `nomic-embed-text` (embeddings). Start Ollama before runs.
- Tavily web search, free tier (1,000 credits a month; 585 used in December). Key in `.env`, never printed.
- Python with uv; numpy, pypdf. Tests: `uv run python -m unittest discover -s tests -q`.
- Repo: GitHub, private; last push 2026-12-15.
