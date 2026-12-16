# Now

Read this first. Act on it. Open the big docs only when a step needs them.
**Template, rewritten (never appended) at the end of every session; at most 15 lines.** Finished work moves to the phase results doc or `decisions.md`; open items to the carry-over list in `docs/status.md`.

- **Phase:** 5, validation (D79). Goal: is the work of Phases 0 to 4b useful beyond monitors, and can it become a useful tool? Plan: `docs/phase5-plan.md`. Round A (as built) running; 1 of 30 done (H1).
- **Commits (VR, 2026-12-16):** local commits are fine; no push to GitHub until Phase 5 is complete, unless VR says yes (maybe a separate branch then).
- **Last result:** 4b test without brand (the headline since D78): accuracy 93.6%, coverage 56.4%.
- **Round A runner:** `validation/round_a.py` (products `validation/products.csv`, field lists `validation/fields.py`, output `data/validation/`, gitignored). Search D82, download cap D83.
- **Done 2026-12-16 (session 2):** D85: download order kept (brand site, spec pages and PDFs, the rest); retailers second decided after Round A. H1's battery error was ours (number reader takes the first number), not the page's. Assumption #47 (big retailers block us, VR sure) added; #43 measured: 14 of 30 products have no code, 6 bookcases only a shelf count ("5-Shelf"), so Round A will find no page for about half (expected by the plan; saved searches are reused in Round B, so the credits are not wasted).
- **Round A done** (`docs/phase5-results.md`): monitors tie with 4b; 9 of 30 new products right page, 4 wrong (2 out unseen at high), 13 lost at the code filter. D89: full seller titles for the 30.
- **Round B (D90) built:** `enrichment/matching.py` (blocking by brand + identity words; score = rarity-weighted two-way word overlap, codes as one unit, near-copy code halves the score), `validation/round_b.py`, pick-largest setting, long-page cut. Pass mark 0.55 from 116 dev monitor pages Claude labeled (`validation/labels/`, `validation/tune_pass_mark.py`): 64 accepted, 1 wrong (old rules: 64, 0).
- **Running (2026-12-16):** Round B on old titles (0 credits), new titles (new searches, cap 75), then the 10 monitors. Log `data/validation/run_b_2026-12-16.log`; pages and scores `data/validation/round_b_pages.csv`.
- **Next:** grade page identity for both title runs and values (D87, check grading on monitors first, #48); monitors vs 4b via `validation/score_monitors.py` (needs pointing at round_b_mon_monitors.csv); write Round B in `docs/phase5-results.md`; D79 verdict with VR.
- **No predictions, no hand review this phase (D88).**
- **Pace (VR):** one step at a time, no jumping ahead, no more reviews of the same data. Short replies: tables and a few lines, no paragraphs.
- **Quiz:** today's (2026-12-16) not done yet; offer at the end of the day. Revisit items due, at most 5. Weekly review due 2026-12-21.
- **Standing:** fully automatic, within site rules, not category-specific. Rule 17 before any long run. Model 4B Instruct only (D58). Tavily 370 of 1,000 credits this month.
