# Now

Read this first. Act on it. Open the big docs only when a step needs them.
Keep it under 20 lines; rewrite it at the end of every session.

- **Phase:** 4b, page coverage. Goal: a usable page for as many products as possible, fully automatic, 0 wrong-product pages.
- **Done 2026-12-15:** 10-product Tavily test (`enrichment/page_search.py`, `scripts/tavily_test.py report`). Known 4 of 5, unknown 1 of 5, **1 wrong-product page** (Acer sibling SKU "Vero B247Y Gbmiprzx" passed our identity check on the family code B247Y). Fail by the rule set up front. Fault is our identity check, not Tavily.
- **Waiting on VR (decision):** Claude's pick: tighten the identity check (a page naming a different variant or part code of the same family is rejected), re-check the same downloaded pages (no new searches), then judge again. D66's written fallback is "same 10 through Exa", which would not fix this.
- **Then:** explain-back on the search keep rule (rule 12, owed). Then the 128 products without a page. Other gaps seen: blocks (MSI), JavaScript pages (Philips country sites, needs Playwright, VR's OK to install), PDFs with no title dropped by the keep rule (HP), search noise (Samsung).
- **Quiz:** moved to the end of 2026-12-15 (VR). Not done yet.
- **Rule 17 (CLAUDE.md):** constraints first, options compared on cost, test one item before scaling, no "want me to" until VR chooses.
- **Requirement (VR):** the tool must run with no manual work and not depend on one category.
- **Model:** 4B Instruct only (D58).
- **Later, no rush:** remove the unused `qwen3:4b` Thinking model (2.5 GB)? Pending: reword the "Phase 4 story" revisit item to test lessons, not the 38% figure?
