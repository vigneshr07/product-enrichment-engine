# Now

Read this first. Act on it. Open the big docs only when a step needs them.
Keep it under 20 lines; rewrite it at the end of every session.

- **Phase:** 4b, page coverage. Goal: a usable page for as many products as possible, fully automatic, 0 wrong-product pages.
- **Done 2026-12-15:** Tavily search (D66), sibling check (D67), staged download (D68). Stage 1: 76 of 128 products got a usable page (`data/library_4b_status.csv`, pages in `data/library_4b/`). Extraction fixes built: D60 "up to" resolutions, D61 dimension order, screen size units and range, evidence check A (colon/bullet/pipe = space) and B (quote runs on to its unit). Replay of Phase 4 dev answers (`fix-dev-page`): 13 right values gained, 0 wrong let in, 1 right lost to D60.
- **Short-code rule built (VR, 2026-12-15):** a code of 4 characters or fewer needs our part code on the page, else held; a resolution is never a model code. All 6 wrong pages out; usable products 76 -> 68. Explain-back parked (revisit list, due 2026-12-18).
- **Multi-model check and stage 2 done (Claude's design, VR handed over, 2026-12-15):** pages naming another code of our family are held; short-code rule and this check now in the library lookup too (U2717D page dropped). Stage 2: usable products 66 -> **82 of 128**, 0 wrong in the hand-check. Left: 17 all rejected, 12 needs browser, 8 held, 8 no candidate, 1 blocked. Possible variants still open: Lenovo T2224z, Acer VG271U P.
- **Later the same day (D69):** dot fix in the page-head code match (usable 82 -> **84 of 129**), "needs browser" split from "too few specs" (8 products have a truly empty page), certificate test (HP server fault, no fix, 0 products), loose search built (`--loose`, brand + model code only); one-product test 0 new candidates.
- **Waiting on VR:** (1) run the loose search on the other 44 products without a page (at most 88 credits, about 2 min, then a staged download); prediction first (rule 3). (2) Explain back the dot rule (rule 12). Then discuss, as VR asked: bot-check pages as blocks, held pages, Icecat off-limits, other design points. Browser parked.
- **After that:** D57 video ports; re-score the Phase 4 baseline with today's scorer; one 4B dev run with the new pages, scored two ways; test once; close the phase.
- **Quiz:** moved to the end of 2026-12-15 (VR). Not done yet.
- **Rule 17:** constraints first, options compared on cost, test one item before scaling, no "want me to" until VR chooses.
- **Requirement (VR):** the tool must run with no manual work and not depend on one category.
- **Model:** 4B Instruct only (D58). Playwright + Firefox installed, only for pages that load nearly empty, never past a block (D30).
- **Later, no rush:** remove `qwen3:4b` Thinking (2.5 GB)? Reword the "Phase 4 story" revisit item? A tally of prediction labels.
