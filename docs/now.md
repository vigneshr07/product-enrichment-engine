# Now

Read this first. Act on it. Open the big docs only when a step needs them.
Keep it under 20 lines; rewrite it at the end of every session.

- **Phase:** 4b, page coverage. Goal: a usable page for as many products as possible, fully automatic, 0 wrong-product pages.
- **Done 2026-12-15:** 10-product Tavily test (`enrichment/page_search.py`, `scripts/tavily_test.py report`). Known 4 of 5, unknown 1 of 5, **1 wrong-product page** (Acer sibling SKU "Vero B247Y Gbmiprzx" passed our identity check on the family code B247Y). Fail by the rule set up front. Fault is our identity check, not Tavily.
- **Built (D67, VR):** sibling check; a page showing another part code or version tag of the family is HELD, not used. Offline sample checks pass. `page_verify --recheck` re-checks the saved pages with no downloads.
- **Waiting on VR, in order:** (1) explain-back on the sibling check (rule 12); (2) prediction, then `--recheck` on the 52 pages; (3) explain-back on the search keep rule (owed). Open before the 128 run: a no-manual-work rule for held pages (D67).
- **Playwright + its Firefox installed 2026-12-15 (VR's OK), 307 MB in ~/Library/Caches/ms-playwright.** One-page check: Philips India page loads (7 s) but still shows 4 specs; Philips keeps specs behind a tab. Browser step not built yet.
- **Then:** the 128 products without a page. Other gaps seen: blocks (MSI), JavaScript pages (Philips country sites, needs Playwright, VR's OK to install), PDFs with no title dropped by the keep rule (HP), search noise (Samsung).
- **Quiz:** moved to the end of 2026-12-15 (VR). Not done yet.
- **Rule 17 (CLAUDE.md):** constraints first, options compared on cost, test one item before scaling, no "want me to" until VR chooses.
- **Requirement (VR):** the tool must run with no manual work and not depend on one category.
- **Model:** 4B Instruct only (D58).
- **Later, no rush:** remove the unused `qwen3:4b` Thinking model (2.5 GB)? Pending: reword the "Phase 4 story" revisit item to test lessons, not the 38% figure?
