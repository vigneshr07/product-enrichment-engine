# Now

Read this first. Act on it. Open the big docs only when a step needs them.
Keep it under 20 lines; rewrite it at the end of every session.

- **Phase:** 4b, page coverage. Goal: a usable page for as many products as possible, fully automatic, 0 wrong-product pages.
- **Done 2026-12-15:** 10-product Tavily test (`enrichment/page_search.py`, `scripts/tavily_test.py report`): first run failed (1 wrong page, Acer sibling). Sibling check built (D67: held, not used). Re-check: 16 usable, 0 wrong, known 4 of 5, unknown 1 of 5. **Meets the pass rule**, but the fix was built on the same pages.
- **Waiting on VR (decision):** Claude's pick: fix the search keep rule first (also look for the code in Tavily's text snippet; keep PDFs with no title; save snippets in the raw log), then the 128 products without a page (62 dev, 66 test, 256 searches). Download step estimated 30 to 45 minutes (about 650 pages, 2 s apart), more than D66's 15-minute cap: run it in the background, it saves after every page.
- **Open, blocks the extraction run (not the search):** a no-manual-work rule for held pages (D67).
- **Playwright + its Firefox installed (307 MB).** Philips India page renders but specs sit behind a tab. Browser step not built; decide after the 128 run shows how many "needs browser" pages there are.
- **Quiz:** moved to the end of 2026-12-15 (VR). Not done yet.
- **Rule 17 (CLAUDE.md):** constraints first, options compared on cost, test one item before scaling, no "want me to" until VR chooses.
- **Requirement (VR):** the tool must run with no manual work and not depend on one category.
- **Model:** 4B Instruct only (D58).
- **Later, no rush:** remove the unused `qwen3:4b` Thinking model (2.5 GB)? Pending: reword the "Phase 4 story" revisit item to test lessons, not the 38% figure?
