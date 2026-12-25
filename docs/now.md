# Now

Read this first. Rewritten (never appended) at the end of every session; at most 15 lines.

- **Phase 6 (agent version vs fixed pipeline):** built, tuned on the old 40, final run on the fresh 45 done (2026-12-26). Details and tables: `docs/phase6-plan.md`, "Final run". Only the verdict, the story and the LangGraph toy are left.
- **Result, a tie (D51):** agent 150 of 276 values right (54%), fixed pipeline 144 (52%), Phase 5 138 (50%). Accuracy 86%, 84%, 85%. Wrong and unseen: 2, 4, 6. Search cost with nothing saved: about 2.9 credits per product for the agent, 1.8 for the fixed pipeline; about 64 and 29 seconds.
- **OPEN, VR decides later: which version is the default?** VR leans towards the agent as the right direction; Claude's pick was the fixed pipeline (same result, cheaper). Don't push either; D98 says the better one becomes the default and has no rule for a tie. Log the choice as a decision.
- **Facts for that decision:** this tests our agent, not agents in general. About 4 in 10 of its searches (30 of 77 requests) were ordered by our own rule D118 (search before the 4th page); pages with new facts followed 4 of those 30 and 6 of the 47 it chose itself. On the 11 products where the fixed pipeline has no usable page, the agent got 8 of 62 right against 7, for 18 credits, so "agent only for the leftovers" adds 1 value on this data. D118 is still "keep or drop".
- **Breakdown per category (2026-12-26, VR asked):** `docs/phase6-results.md`. The category decides the score (12% to 85%), not the version (4 points at most). The agent's 2 unseen against 4 is weak evidence: same 2 bookcase title widths in both; the fixed pipeline's other 2 are an arguable key cell and a 4 g near miss; the agent reviews all 10 monitors. Monitors: about half the missed values are on a page we read (rough, to hand-check).
- **What limits both:** finding a usable page (67% right with one, 10% without, for the agent); 8 of its 12 products without one are bookcases. Many sites refuse us. The fresh 45 are used up as a clean test: changes made from these results need new products to prove them.
- **Known faults, not fixed:** "no data" on a page is read as noise cancelling "no" (NH10); a less complete page can replace a full port list (Dell P2425H); a sister product's page can overwrite the seller's title (low, reviewed).
- **After the verdict:** the 2-minute Phase 6 story, the LangGraph toy (D109), then Phase 7 with its phase start checks (rule 10).
- **Owed by VR:** explain-backs for D94, D95, the two-pass method, the offline fix, the grader, and D121/D122 (due 2026-12-28). Weekly review overdue since 2026-12-21; daily quiz at the first session of the day.
- **Git:** the repo is public. Everything up to this handoff was pushed on 2026-12-26. Each push needs VR's yes. Tavily: about 282 credits left in December.
- **Pace (VR):** one step at a time; short replies; docs short and simple. Predictions before scored runs (rule 3).
