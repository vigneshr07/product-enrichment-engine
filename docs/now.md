# Now

Read this first. Rewritten (never appended) at the end of every session; at most 15 lines.

- **Phase 7, the route to the goal (D139 to D161).** The one list is at the top of `docs/phase7-plan.md` ("Where the phase stands"). Keep it current. No deadlines (D148).
- **Goal:** 90 to 95% coverage, at least 95% accuracy, all categories together; a direction, not a pass mark.
- **Numbers today (run D, 2026-12-28, the clean 40, studied products, with copies, once, frozen commit `cce2f52`):** everything the tool writes 81% coverage and 96% accuracy (before Phase 7: 75% and 87%); out with no person 45% and 99% (89 of 90); after a perfect review at best 85%. 22 of 40 products have every key value right. **Allowed words: reached on studied products, not yet confirmed.** Coverage is 9 points short; the page ceiling is about 90%.
- **The 38 misses by step (the list that picks the work):** 9 turned away by our own checks (fixed in general, D156, not rerun), 9 no usable page, 8 on no page we read, 6 port counts, 3 the judge believed a wrong value, 2 the judge refused, 1 wrong out.
- **Built 2026-12-28:** the release rule (`enrichment/release.py`), the command (`validation/phase7.py run|seed|report`), one command from a product file (`validation/run_set.py`; never run live), the loader for test sets with copies. 502 tests pass. Judge answers are saved by request: a rerun pays nothing.
- **Decided 2026-12-28:** D154 a size range is its top value; D155 a value only the seller's title states goes to a person; D156 a judge value our code cannot re-read goes to a person; D157 run E has 40 products; D158 changed by D161; D159 VR checks the out values, the disagreements and 20 others; D160 two rows, as shipped and with copies; D161 run E on hold, VR picks the products.
- **Run E (never-seen products) is ON HOLD (D161).** The helpers' 40 products are not used (list for VR: `review/never_seen_products_picked_by_helpers.csv`; their sealed key `validation/labels/answer_key_new.csv` is unopened). Waiting for VR's own list (category, seller's title, brand). Then, in order: who drafts its key; VR's guess and signature (section "Run E" in the plan); one development product through `run_set.py` (VR's yes, about 2 credits); the freeze; the run.
- **VR's review of run D** (`review/review_run_d.xlsx`) is best effort and blocks nothing.
- **Spent:** 2.98 of 18 dollars on the judge. Search credits today: 0. About 280 left this month.
- **Parked, to put to VR (D151):** the title filter ("read all 20": 1,071 results, 738 kept on the clean 40); mandatory fields per category; key specs per category. Proposed by Claude, not decided: a cold review of the new code by one fresh reviewer before run E's freeze.
- **Owed to VR:** the Phase 6b 2-minute story; the multi-agent walk-through; a second idempotency example (a payment retried after a timeout). Quizzes: questions from what was new that day; a concept answered right drops off (VR, 2026-12-28).
- **Git:** the repo is public; each push needs VR's yes. Pushed up to `12522b9`; later commits are local. Answer keys and the `review/` folder are local only.
