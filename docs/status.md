# Status

Where the project stands. The next step is in `docs/now.md`; why things were decided is in `docs/decisions.md`. Short version, rewritten 2026-12-16; the long one is in git history at `b9291d0`.

**Current:** Phase 7, the route to the goal (D139 to D169), ran from 2026-12-27 and closed on 2026-12-29. Final test, 40 never-seen products, the tool as shipped: everything written 67% coverage and 94.8% accuracy; out with no person 35% and 96% (76 of 79). With saved copies (test only): 73% and 97%; 40% and 99%. On the clean 40 (studied, with copies): 81% and 96%; 45% and 99%. **Next: Phase 8** (one path from any product file to a filled file, then hardening), then Phase 9 (upload page, API, write-up).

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
| 6 | Agent version against the fixed pipeline | closed 2026-12-27 (D140) | a tie (VR, 2026-12-27) on the same 25 products (pipeline 84 right, 14 wrong; agent 80 right, 17 wrong); the fixed pipeline stays the default | `phase6-results.md` |
| 6b | Retrieval and reading fixes; read all search results; the clean test | closed 2026-12-27 (D140) | clean 40: coverage 55% to 70% (75% with saved copies), accuracy 87% | `phase6b-results.md`, `phase6b-20pages.md`, `review-and-route-2026-12-27.md` |
| 7 | The route to the goal: agreement between sites, a hosted judge, a release rule, one command | closed 2026-12-29 (D169) | 40 never-seen products: coverage 67%, accuracy 94.8%; out with no person 35% at 96%. Coverage is held down by access: 11 of 40 products had no usable page, 6 of them on sites that refuse us | `phase7-results.md` |

## Carry-overs (open items)
- **Weight with or without the cable (2026-12-25):** a shop page gave 345 g for the DT 770 Pro and did not say it includes the cable (key: 270 g without); it went out unseen. Fix 14 only catches pages that say "with cable".
- **A size-less value passes as the asked size (2026-12-25, toy):** the agent took a shop's width with no size named as Size B's. The quote check can't see it. Same family as the wrong-variant reads (D100). Rule decided (D108: hold it, keep looking, else review); built in the toy only.
- **Confidence levels:** the order holds on both Phase 7 tests (run E: high 94%, medium 90%, low 82%), which it did not on the fresh 45 (2026-12-16). High alone is under the 95% promise; the release rule decides what goes out. The level is not recomputed when the judge changes a value.
- **Not rerun with the offline fix (D96):** the D92 before/after and the D93 model comparison.
- **Canary set (proposed 2026-12-16):** a few products from another category, run at every phase end, so monitor-only (or any one-category) habits show up early.
- **Backup:** everything up to the end of 2026-12-28's work is pushed to GitHub main (2026-12-29, VR). Answer keys, `review/` and the private docs exist only on this Mac. No Time Machine disk.
- **Long pages in the monitor path:** the page tier still fails on pages over 8,192 tokens; the Phase 5 runner cuts to 16,384. Phase 8.
- **Rejection counts per reason** in a run report; dimensions are rejected for about 45% of monitors. Phase 8.
- **Monitor dev misses (D77):** color 4.1% and refresh rate 3.5% wrong, above the 3% cap.
- **Open definitions:** DisplayPort and HDMI outputs as their own type (D57, parked); USB-C direction (#50); quotes from non-English pages (#3).
- **Answer key:** hand-check the other 70 dev monitors before Phase 8: **still open, due now; VR to say whether it is still worth it** (Phase 8 does not aim at accuracy).
- **4b page audit as a script;** the "replayed:" marker repeats (cosmetic).
- **CLAUDE.md tune-up** (drop lines that repeat the global file); the hosted judge was added to its model list on 2026-12-29.
- **`docs/functional-spec.md` describes the tool after Phase 5;** marked out of date, the rewrite belongs to Phase 8.
- **The one command reads only the project's two test files** (`validation/run_set.py`, `new` and `clean`); any product file is Phase 8.
- **Housekeeping:** remove the unused `qwen3:4b` Thinking model (2.5 GB)?

## Tools in use
- Hosted judge: Claude Sonnet 5.6 through the Anthropic API, one call a product (D142, D153); 7.16 of 18 dollars spent, the code stops at 18. Key in `.env`.
- Ollama (local): `qwen3:4b-instruct-2507-q4_K_M` (pipeline), `qwen3:8b-q4_K_M` and `gemma3:12b` (benchmarks), `nomic-embed-text` (embeddings). Start Ollama before runs.
- Tavily web search, free tier (1,000 credits a month; about 77 left in December after run E, counted from VR's dashboard figure of 140). Key in `.env`, never printed.
- Python with uv; numpy, pypdf. Tests: `uv run python -m unittest discover -s tests -q`.
- Repo: GitHub (`vigneshr07/product-enrichment-engine`), **public** (checked 2026-12-25; this file said private until then). Nothing private in docs.
