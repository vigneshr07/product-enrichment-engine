# Now

Read this first. Act on it. Open the big docs only when a step needs them.
Keep it under 20 lines; rewrite it at the end of every session.

- **Phase:** 4b, page coverage. Goal: a usable page for as many products as possible, fully automatic, 0 wrong-product pages.
- **Decided:** sources D64 (manufacturer first, then best other source; Icecat copies out; no VPN past blocks). Page checks D65 (built, tested). Search = **Tavily only** (D66, VR 2026-12-15); Exa only as fallback. Sitemaps tried and dropped. Acer blocks non-browser clients on purpose: acer.com off-limits.
- **Next step (after VR's limit resets, on VR's "go"):** 10-product Tavily test. 5 with a known right page, 5 without (Acer included). Pass = right page for at least 4 of 5 known, 0 wrong-product pages. Then the 128 products without a usable page (62 dev, 66 test). Cap: stop and report past 15 minutes or 300 searches.
- **Then:** download and check candidates (`enrichment/page_verify.py`); Firefox via Playwright for JavaScript pages (install needs VR's OK); extraction fixes (D57, D60, D61, screen size, color); ONE 4B dev run; test once.
- **Ready:** Tavily key in `.env` (`TAVILY_API_KEY`).
- **Rule 17 (CLAUDE.md):** constraints first, options compared on cost, test one item before scaling, no "want me to" until VR chooses.
- **Don't ask VR:** technical "how" choices (decide, record as Claude's, VR vetoes). No side questions at session start.
- **Requirement (VR):** the tool must run with no manual work and not depend on one category.
- **Model:** 4B Instruct only (D58). The 4B Thinking (`qwen3:4b`) is not used in 4b.
- **Waiting on VR:** "go" for the 10-product test. Later, no rush: remove the unused `qwen3:4b` Thinking model (2.5 GB)? Sitemap cache deleted 2026-12-15 (VR's OK).
