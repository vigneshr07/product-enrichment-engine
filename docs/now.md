# Now

Read this first. Act on it. Open the big docs only when a step needs them.
Keep it under 20 lines; rewrite it at the end of every session.

- **Phase:** 4b, page coverage. Goal: a usable page for as many products as possible, fully automatic, 0 wrong-product pages.
- **Done 2026-12-15:** 10-product Tavily test passed after the sibling check (D67). Keep rule fixed (snippet, untitled PDFs). Sibling check over the 72 library pages: 1 false alarm, 0 real siblings. 128-product search: 256 searches, 1,264 candidates (`data/page_candidates.csv`).
- **Running / just ran:** stage 1 download (D68, VR's design): `page_verify --staged --products <128 ids>` (ids from `page_finder.products_without_page()`). Resumable: rerun the same command to continue.
- **Next:** count usable / held / needs browser / nothing per product; hand-check every usable page's title for wrong products; score VR's prediction (about 120 of 128 usable, think so; more than 10 wrong pages, guessing). Then (VR, 2026-12-15) the **extraction fixes** next: D57 video ports, D60 "up to" resolutions, D61 dimension order, screen size and color definitions (core logic: VR describes, Claude builds). Stage 2 and the held-page rule after that.
- **Open, blocks the extraction run (not the search):** a no-manual-work rule for held pages (D67).
- **Playwright + its Firefox installed (307 MB):** only for pages that loaded but came back nearly empty, never to get past a block (D30).
- **Quiz:** moved to the end of 2026-12-15 (VR). Not done yet.
- **Rule 17:** constraints first, options compared on cost, test one item before scaling, no "want me to" until VR chooses.
- **Requirement (VR):** the tool must run with no manual work and not depend on one category.
- **Model:** 4B Instruct only (D58).
- **Later, no rush:** remove `qwen3:4b` Thinking (2.5 GB)? Reword the "Phase 4 story" revisit item to test lessons, not the 38% figure? A tally of prediction labels from the learning log (offered to VR).
