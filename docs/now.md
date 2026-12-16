# Now

Read this first. Act on it. Open the big docs only when a step needs them.
**Template, rewritten (never appended) at the end of every session; at most 15 lines.** Finished work moves to the phase results doc or `decisions.md`; open items to the carry-over list in `docs/status.md`.

- **Phase:** 5, validation (D79). All results so far: `docs/phase5-results.md` (Round A, Round B, values vs VR's answer key, loss map, 21 findings, fixes before/after, 3 models). No done criteria were set for Phase 5 (missed; VR: judge on the final rerun).
- **Commits (VR, 2026-12-16):** local commits are fine; no push to GitHub until Phase 5 is complete, unless VR says yes.
- **Answer key:** `validation/labels/answer_key_30_manufacturer_verified.xlsx` (VR), as CSV `answer_key_30.csv`. 6 rows cite a home page (B4, B5, B7, B8, B9, T10): not yet checked against a product page.
- **D91:** coverage target 95% in every category; acceptance below it is a human call after enrichment.
- **D92 built:** 16 fixes behind switches (`enrichment/fixes.py`, `ENRICH_FIXES=all`); runner `validation/round_b.py --offline --fixes all [--model]` with an answer cache; compare with `validation/compare_fixes.py <tags>`.
- **Measured offline, same pages (tags base, fix):** accuracy 91% to 97%, coverage 54% to 67%, rejected 46 to 26, wrong out unseen 2 to 0. Fix 15 ("no") never fired.
- **D93:** 4B stays (8B 96%/63%, Gemma 12B 94%/63%, both slower).
- **Next (VR: "don't start" until VR says so):** the one paid rerun (D92). VR picked 45 fresh products: `validation/fresh_products_2026-12-16.md` (monitors, headphones, bookshelves 10 each; apparel 10, furniture 5). Field lists for apparel and furniture approved (D94, in `validation/fields.py`). The 45 are in `validation/products.csv` (ids N...). VR's key for all 75 converted to the tool's values (D95, `validation/labels/answer_key_75.csv`). Next, each on VR's go: cost table and ONE test product (rule 17), then the run (about 45 to 90 credits) plus the old 30 and 10 test monitors on saved searches (0 credits), all fixes on. Tavily 505 of 1,000 used.
- **Open from the loss map:** coverage still 67% vs the 95% target; left: pages that lack the value, no page (blocking, domain scorecard parked), model misses, "no" values.
- **No predictions, no hand review this phase (D88).** Pace (VR): one step at a time, no jumping ahead, no more reviews of the same data. Short replies: tables and a few lines.
- **Quiz:** today's (2026-12-16) not done; offer at the start of the next session's day. Weekly review due 2026-12-21.
- **Standing:** fully automatic, within site rules, not category-specific. Rule 17 before any long run.
