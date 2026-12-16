# Now

Read this first. Act on it. Open the big docs only when a step needs them.
**Template, rewritten (never appended) at the end of every session; at most 15 lines.** Finished work moves to the phase results doc or `decisions.md`; open items to the carry-over list in `docs/status.md`.

- **Phase:** 5, validation (D79). Goal: is the work of Phases 0 to 4b useful beyond monitors, and can it become a useful tool? Plan: `docs/phase5-plan.md`. Nothing run on the web yet.
- **Commits (VR, 2026-12-16):** local commits are fine; no push to GitHub until Phase 5 is complete, unless VR says yes (maybe a separate branch then).
- **Last result:** 4b test without brand (the headline since D78): accuracy 93.6%, coverage 56.4%.
- **Done 2026-12-15:** three review passes (`docs/review-phases-0-to-4b.md`), fixes D78, decisions D79 to D81, assumptions 42 to 45, later phases moved by one.
- **Now:** Round A runner `validation/round_a.py` (products `validation/products.csv`, field lists `validation/fields.py`, output `data/validation/`, gitignored). Search changed by D82: 20 results, brand's own site first (no brand list), then spec pages and PDFs. First H1 try (shop page, weight wrong) set aside in `data/validation/h1_first_try/`.
- **H1 rerun (2026-12-16, D82):** 1 credit, 34 s. Sony's own pages ranked first but all refused us (403, 7 sites; D30: a block is final). Page used: fullspecs.net. Right: over-ear, wireless, noise cancelling yes. Wrong: battery 30 h (field asks the longest, page says 40 h NC off). Weight "250 gm" removed: "gm" missing from the field list's units (Claude's miss). Went to review. Next: VR decides on the two fixes (unit "gm", nothing to change in the engine), then VR's prediction, then the other 29.
- **Waiting on VR (ask one at a time, short):** (1) VR said "let's stick to that" after the voice assistant proposed: when the brand site blocks us, big retailers (Best Buy, B&H) before third-party spec sites like fullspecs.net (it gave the wrong battery), plus maybe cross-checking 2 or 3 pages. Unclear if that means "change the ranking" or "keep it": confirm before building. (2) Add "gm" to the weight units? (3) VR's prediction for the other 29 (rule 3). Later: the "same product" rule (before Round B), a backup of `data/`.
- **Pace (VR):** one step at a time, no jumping ahead, no more reviews of the same data. Short replies: tables and a few lines, no paragraphs.
- **Quiz:** 2026-12-15 moved to the end of the day (VR). From 2026-12-16 revisit items are due, at most 5 per quiz. Weekly review due 2026-12-21.
- **Standing:** fully automatic, within site rules, not category-specific. Rule 17 before any long run. Model 4B Instruct only (D58). Tavily 370 of 1,000 credits this month; Phase 5 needs about 90.
