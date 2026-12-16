# Now

Read this first. Act on it. Open the big docs only when a step needs them.
**Template, rewritten (never appended) at the end of every session; at most 15 lines.** Finished work moves to the phase results doc or `decisions.md`; open items to the carry-over list in `docs/status.md`.

- **Phase:** 5, validation (D79). Goal: is the work of Phases 0 to 4b useful beyond monitors, and can it become a useful tool? Plan: `docs/phase5-plan.md`. Round A (as built) running; 1 of 30 done (H1).
- **Commits (VR, 2026-12-16):** local commits are fine; no push to GitHub until Phase 5 is complete, unless VR says yes (maybe a separate branch then).
- **Last result:** 4b test without brand (the headline since D78): accuracy 93.6%, coverage 56.4%.
- **Round A runner:** `validation/round_a.py` (products `validation/products.csv`, field lists `validation/fields.py`, output `data/validation/`, gitignored). Search D82, download cap D83.
- **Done 2026-12-16 (session 2):** D85: download order kept (brand site, spec pages and PDFs, the rest); retailers second decided after Round A. H1's battery error was ours (number reader takes the first number), not the page's. Assumption #47 (big retailers block us, VR sure) added; #43 measured: 14 of 30 products have no code, 6 bookcases only a shelf count ("5-Shelf"), so Round A will find no page for about half (expected by the plan; saved searches are reused in Round B, so the credits are not wasted).
- **Waiting on VR (ask one at a time, short):** (1) Add "gm" to the weight units (field-list fix, fits Round A)? (2) VR's prediction for the other 29 (rule 3), now knowing about the codes. Then run them (rule 17: credits about 4 to 5 per no-code product, about 90 in all; 630 left). Later: "take the largest number" is an engine change, logged as a Round A finding, for Round B; the "same product" rule (before Round B); a backup of `data/`.
- **In Round A results:** tag each wrong value "bad page" or "bad extraction" (D85); count blocks per site (#46, #47).
- **Pace (VR):** one step at a time, no jumping ahead, no more reviews of the same data. Short replies: tables and a few lines, no paragraphs.
- **Quiz:** today's (2026-12-16) not done yet; offer at the end of the day. Revisit items due, at most 5. Weekly review due 2026-12-21.
- **Standing:** fully automatic, within site rules, not category-specific. Rule 17 before any long run. Model 4B Instruct only (D58). Tavily 370 of 1,000 credits this month.
