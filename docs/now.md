# Now

Read this first. Rewritten (never appended) at the end of every session; at most 15 lines.

- **Phase 7 is closed (VR, 2026-12-29, D169). Results: `docs/phase7-results.md`.** On 40 never-seen products, as shipped: 67% coverage, 94.8% accuracy written (147 of 155); out with no person 35%, 96% (76 of 79).
- **Goal:** 90 to 95% coverage, at least 95% accuracy, a direction; no deadlines (D148). Coverage is held down by pages: 11 of 40 products had none that was usable. Sites that refuse us are accepted as the limit (D167). 90 to 95% for all categories is out of reach by web reading alone.
- **Next session, in this order:** (1) the daily quiz, from what was new on 2026-12-28; (2) the Phase 7 2-minute story (VR); (3) a pass with VR over `docs/phase8-plan.md`, then rewrite it: it is an old draft with two new tables on top. That pass is Phase 8's opening gate: its assumptions, its ceiling, the carry-overs in `docs/status.md`.
- **Before any new run:** the 32 confirmed findings of the code review (top of `docs/phase8-plan.md`). Five can let a wrong value out; none touched the result above. Not fixed, not yet approved to fix.
- **The 15-item backlog is in the same file,** in Claude's order; VR has not ordered it. Nothing in it is approved to build. Largest: fewer right values sent to a person (VR doubts letting "medium" out).
- **Test hygiene:** the clean 40 and run E's 40 are used up: no rerun, no tuning on them. Never rerun `phase7.py run <category> pages20C` (it would overwrite run D's files; a copy is in `data/validation/run_d_2026-12-28_cce2f52/`). Unused: 37 products of VR's list, the helpers' 40 with a sealed key.
- **Money and credits:** 7.16 of 18 dollars spent on the judge; about 77 search credits left in December.
- **Waiting for VR:** the explain-back on confidence (why "the levels are in the right order" is not "high is accurate enough to publish"); whether to erase the old answer keys from the public history; deleting `data/validation/review_run_d.html`, a file VR did not ask for.
- **Owed to VR:** the Phase 6b 2-minute story; the multi-agent walk-through; a second idempotency example (a payment retried after a timeout). Weekly review due 2027-01-02.
- **Git:** public repo, each push needs VR's yes. Everything up to the end-of-day note of 2026-12-29 is pushed; later commits are local. Answer keys and `review/` are local only.
