# Now

Read this first. Act on it. Open the big docs only when a step needs them.
**Template, rewritten (never appended) at the end of every session; at most 15 lines.** Finished work moves to the phase results doc or `decisions.md`; open items to the carry-over list in `docs/status.md`.

- **Phase:** 5, validation (D79). Goal: is the work of Phases 0 to 4b useful beyond monitors, and can it become a useful tool? Plan: `docs/phase5-plan.md`. Round A (as built) running; 1 of 30 done (H1).
- **Commits (VR, 2026-12-16):** local commits are fine; no push to GitHub until Phase 5 is complete, unless VR says yes (maybe a separate branch then).
- **Last result:** 4b test without brand (the headline since D78): accuracy 93.6%, coverage 56.4%.
- **Round A runner:** `validation/round_a.py` (products `validation/products.csv`, field lists `validation/fields.py`, output `data/validation/`, gitignored). Search D82, download cap D83.
- **Done 2026-12-16 (session 2):** D85: download order kept (brand site, spec pages and PDFs, the rest); retailers second decided after Round A. H1's battery error was ours (number reader takes the first number), not the page's. Assumption #47 (big retailers block us, VR sure) added; #43 measured: 14 of 30 products have no code, 6 bookcases only a shelf count ("5-Shelf"), so Round A will find no page for about half (expected by the plan; saved searches are reused in Round B, so the credits are not wasted).
- **Also 2026-12-16:** "gm" added to weight units. D86: 10 golden test monitors added as a control (40 products), list in D86; runner change not built yet. D87: VR does no hand checking; Claude grades the 30, monitors scored by the answer key; assumption #48 (Claude's grades are trustworthy) to check.
- **Waiting on VR (ask one at a time, short):** (1) OK for the build plan: monitors in the runner (descriptions, monitor settings, Icecat copy check kept). (2) How Claude's grading is checked (#48; proposal: grade the 10 monitors blind, compare with the answer key). (3) VR's prediction for the other 39 (rule 3). Then run (rule 17: about 115 credits, 630 left). Later: "largest number" fix for Round B; the "same product" rule; a backup of `data/`.
- **After the run (VR agreed 2026-12-16):** architect changes to finding pages: split "blocking" (cheap, brand-based, no code needed) from "matching" (a score per page: code if any, brand, title words, key attributes, model as tie-break); pick by score x source trust, not first-that-passes; a second page only for low confidence. Fold the special rules into the score. Order: Round A numbers first, then VR designs the score (Round B). Spec floors confirmed: MIN_SPECS 5 (page_checks.py), FULL_SPECS 15 for brand pages only (page_verify.py).
- **In Round A results:** tag each wrong value "bad page" or "bad extraction" (D85); count blocks per site (#46, #47).
- **Pace (VR):** one step at a time, no jumping ahead, no more reviews of the same data. Short replies: tables and a few lines, no paragraphs.
- **Quiz:** today's (2026-12-16) not done yet; offer at the end of the day. Revisit items due, at most 5. Weekly review due 2026-12-21.
- **Standing:** fully automatic, within site rules, not category-specific. Rule 17 before any long run. Model 4B Instruct only (D58). Tavily 370 of 1,000 credits this month.
