# Now

Read this first. Rewritten (never appended) at the end of every session; at most 15 lines.

- **Phase 7 (D139 to D166).** The one list is at the top of `docs/phase7-plan.md`. No deadlines (D148). Goal: 90 to 95% coverage, at least 95% accuracy, a direction.
- **Phase 7's results doc: `docs/phase7-results.md`.** **Run E is final: confirmed on new products** (40 never-seen, VR's completed key, 219 values). As shipped: 67% coverage, 94.8% accuracy written (147 of 155, just under the goal); out with no person 35%, 96% (76 of 79). With copies (test only): 73%, 97%; 40%, 99% (88 of 89). It passes with no room as shipped.
- **Where the 33 points to full coverage sit:** about 12 behind sites that refuse us (accepted, D167); about 5 where the search missed the page; about 4 our own page reading; the rest judging and single cases. The named causes reach about 76% at most. 90 to 95% for all categories is out of reach by web reading alone.
- **The grading review is in (2026-12-29): every count reproduces; written accuracy is 94.8%, printed as 95%.** Details in the plan. The code review is still open.
- **Next: Phase 8.** Its plan is an early draft with the backlog on top; VR has not ordered the backlog and nothing in it is approved to build.
- **Closing Phase 7 (VR: after the reviews, without the 2-minute story, which is for the next session).** Two independent reviews were started on 2026-12-28: run E's grading, and the code changed since the first cold review. If one moves a headline number, show VR the corrected number before closing. The whole backlog is now at the top of `docs/phase8-plan.md`.
- **VR's review of run D is closed at 22 of 91 rows (D165),** so its row 3 stays an estimate.
- **Test hygiene:** the clean 40 and run E's 40 are used up: no rerun, no tuning on them. Never rerun `phase7.py run <category> pages20C` (it would overwrite run D's files; copy in `data/validation/run_d_2026-12-28_cce2f52/`). Unused: 37 of VR's listed products, the helpers' 40 and their sealed key.
- **Spent:** 7.16 of 18 dollars on the judge. About 77 search credits left this month.
- **Owed to VR:** the Phase 6b 2-minute story; the multi-agent walk-through; a second idempotency example (a payment retried after a timeout). Quizzes: from what was new that day; a concept answered right drops off.
- **Git:** public repo, each push needs VR's yes. Pushed up to `461c6d6` on 2026-12-28 (VR's yes); later commits are local. Answer keys and `review/` are local only.
