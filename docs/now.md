# Now

Read this first. Act on it. Open the big docs only when a step needs them.
**Template, rewritten (never appended) at the end of every session; at most 15 lines.** Finished work moves to the phase results doc or `decisions.md`; open items to the carry-over list in `docs/status.md`.

- **Phase:** 5, validation (D79). Goal: is the work of Phases 0 to 4b useful beyond monitors, and can it become a useful tool? Plan: `docs/phase5-plan.md`. Nothing run on the web yet.
- **Commits (VR, 2026-12-16):** local commits are fine; no push to GitHub until Phase 5 is complete, unless VR says yes (maybe a separate branch then).
- **Last result:** 4b test without brand (the headline since D78): accuracy 93.6%, coverage 56.4%.
- **Done 2026-12-15:** three review passes (`docs/review-phases-0-to-4b.md`), fixes D78, decisions D79 to D81, assumptions 42 to 45, later phases moved by one.
- **Now:** Round A runner `validation/round_a.py` (products `validation/products.csv`, field lists `validation/fields.py`, output `data/validation/`, gitignored). Search changed by D82: 20 results, brand's own site first (no brand list), then spec pages and PDFs. First H1 try (shop page, weight wrong) set aside in `data/validation/h1_first_try/`.
- **Next step:** rerun H1 with D82: `uv run python validation/round_a.py --products H1 --max-credits 4` (VR said go, 2026-12-16). Expect Sony's own page. Show VR the result in a few lines (VR: keep summaries short). Then VR's prediction (rule 3), then the other 29.
- **Waiting on VR:** the prediction for the other 29. Later: the "same product" rule (before Round B), a backup of `data/`.
- **Pace (VR):** one step at a time, no jumping ahead, no more reviews of the same data.
- **Quiz:** 2026-12-15 moved to the end of the day (VR). From 2026-12-16 revisit items are due, at most 5 per quiz. Weekly review due 2026-12-21.
- **Standing:** fully automatic, within site rules, not category-specific. Rule 17 before any long run. Model 4B Instruct only (D58). Tavily 370 of 1,000 credits this month; Phase 5 needs about 90.
