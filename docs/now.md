# Now

Read this first. Rewritten (never appended) at the end of every session; at most 15 lines.

- **Phase:** 5, validation. Results are in (`docs/phase5-results.md`, last section; D94 to D96): 45 fresh products in 5 categories, accuracy 85%, coverage 50% against the 95% target; headphones 78%, monitors 62%, apparel 50%, furniture 20%, bookshelves 12%. Biggest loss: no usable page.
- **Phase 5 is not closed.** Open: VR's sign-off; the piece-by-piece verdict table (done criterion 3); VR's 2-minute story (started on the 2026-12-16 call, not recorded). Doubtful key cells settled by Claude (D100): 4 of 6 unseen wrong values are the tool reading the wrong variant on the brand page.
- **Docs rewritten short (VR, 2026-12-16):** requirements, functional spec, status, README, decisions (one line each) and assumptions (one line each). Full old versions at commit `b9291d0`. Goal reworded with VR (D97 accuracy 95%, D98 vision and end state).
- **Lesson kept:** the generic goal (D46, README since 2026-12-08) never reached requirements, and nothing tested it each phase. Proposed: a small canary set from another category at every phase end.
- **Next after the close (D99, VR):** Phase 6 is the agent version: a model decides each product's searches and pages, using the Phase 5 steps as tools, scored against the fixed pipeline on the 45 fresh products. Start with rule 10 (assumptions, bottleneck, carry-overs), rule 6 (fundamentals, a toy agent loop) and a rule 17 table, search included (Tavily 415 credits left; Exa or another free tier only if both versions use it). Hardening moves to Phase 7 (`docs/phase7-plan.md`).
- **Owed:** explain-backs for D94, D95, the two-pass method and the offline fix (rule 12); grader explain-back parked (revisit list). Quiz skipped today (VR: cheat day). Weekly review due 2026-12-21.
- **Commits:** local only; no push until Phase 5 is complete unless VR says yes. Tavily 585 of 1,000 used.
- **Pace (VR):** one step at a time; short replies; docs short and simple. No predictions this phase (D88). Rule 17 before any long run.
