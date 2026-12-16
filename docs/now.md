# Now

Read this first. Act on it. Open the big docs only when a step needs them.
**Template, rewritten (never appended) at the end of every session; at most 15 lines.** Finished work moves to the phase results doc or `decisions.md`; open items to the carry-over list in `docs/status.md`.

- **Phase:** 5, validation (D79). Goal: is the work of Phases 0 to 4b useful beyond monitors, and can it become a useful tool? Plan: `docs/phase5-plan.md`. Nothing run on the web yet.
- **No commits, no pushes (VR, 2026-12-15):** everything stays local until Phase 5 is complete, unless VR says yes first. Uncommitted work in the folder is expected; never discard it.
- **Last result:** 4b test without brand (the headline since D78): accuracy 93.6%, coverage 56.4%.
- **Done 2026-12-15:** three review passes (`docs/review-phases-0-to-4b.md`), fixes D78, decisions D79 to D81, assumptions 42 to 45, later phases moved by one.
- **Now:** plan accepted by VR with the product list and fields. Round A runner written and checked offline: `validation/round_a.py` (products in `validation/products.csv`, field lists in `validation/fields.py`, output in `data/validation/`, gitignored). 240 tests pass. Downloads as run in 4b (3, then 20), and the log records where each page came in the results, so one run shows cap 3 vs cap 20 (VR chose option C, 2026-12-16). H1 done 2026-12-16: 1 credit, 23 s, right product (a UK shop page, 1st download); 4 values filled, weight wrong (770 g = shipping weight), battery 32 h doubtful, all medium, not sent to review. Next: VR's prediction, then the other 29.
- **Waiting on VR:** the prediction for Round A (rule 3), then a yes for the other 29. Later: the "same product" rule (before Round B), a backup of `data/`.
- **Pace (VR):** one step at a time, no jumping ahead, no more reviews of the same data.
- **Quiz:** 2026-12-15 moved to the end of the day (VR). From 2026-12-16 revisit items are due, at most 5 per quiz. Weekly review due 2026-12-21.
- **Standing:** fully automatic, within site rules, not category-specific. Rule 17 before any long run. Model 4B Instruct only (D58). Tavily 370 of 1,000 credits this month; Phase 5 needs about 90.
