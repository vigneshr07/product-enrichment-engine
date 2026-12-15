# Now

Read this first. Act on it. Open the big docs only when a step needs them.
Keep it under 20 lines; rewrite it at the end of every session.

- **Phase:** 4b, page coverage. Goal: a usable page for as many products as possible, fully automatic, 0 wrong-product pages.
- **Done 2026-12-15 (late, VR on a break, D69, D70):** dot fix (82 -> 84), loose search (84 -> **98 of 129** products usable), 4B dev run with the new pages: **accuracy 98.4% -> 97.1%, coverage 48.5% -> 66.2%**, wrong values 0.7% -> 1.7% (full table and the 9 new wrong values in D70). VR's predictions were close (details in the learning log).
- **Decided 2026-12-15 (D71):** no rule for the Acer B247Y kind of page, known risk (#36); every Icecat site off-limits (no result changes).
- **19 vs 18.5 inch:** D62 stays strict (VR, on the call); nothing changes.
- **Colors:** keep as is (VR); shop-page colors stay medium, no key correction.
- **Bot-check pages:** counted as blocks (D72, VR); 28 relabelled offline, no score change.
- **Search queries:** brand + model code + "monitor" (D73, VR); L17-7 test: postcode pages gone, no usable page. No rerun.
- **Held pages, review sites (D74, VR):** short-code held page = last resort at low; reviews, blogs, forums, comparisons and search-results pages rejected; co.uk bug fixed. Dev: **accuracy 97.5%, coverage 64.9%** (after D75: 0-port entries not scored), wrong 1.4% (run dev-4b-pages-b).
- **D70 calls:** reviewed and kept by VR (still on the revisit list for 2026-12-18, explain-backs).
- **D57:** parked (VR); 1 dev value, key already right.
- **Carry-overs:** 4b design list checked; 4 small fixes built (D76); dev now **97.4% accuracy, 64.7% coverage** (run dev-fix4-page-b, text run dev-fix4-text). Known limits: mini DP / Thunderbolt / USB-C direction (with D57), non-English quotes.
- **Test scored once 2026-12-15 (`test-4b-pages`):** accuracy 93.0% -> 94.4%, coverage 41.4% -> 61.9%, wrong 1.3% -> 2.3%, levels in order, 0 wrong-product pages; write-up `docs/phase4b-results.md` (draft). VR's prediction (96-98%, 68-70%, think so) missed both.
- **Next:** break-it rerun on every matched page, dev and test (criterion 4; plan in `docs/phase4b-plan.md`), prediction first; then sign-off and the phase story (rule 13). Criterion 3 field miss accepted by VR (D77).
- **After sign-off, before Phase 5 (VR asked 2026-12-15, slot proposed by Claude):** repo cleanup, 2 sessions: docs (old handoff notes in status.md, plan files), then code (dead files like sitemaps.py, library_pilot.py, page_finder.py to be checked; repeated logic). No number may move: replay dev runs and diff outputs, 241 tests. Every deletion listed for VR's OK first.
- **Quiz:** not done 2026-12-15 (VR moved it). Due at the next first session of a day.
- **Rule 17:** constraints first, options compared on cost, test one item before scaling, no "want me to" until VR chooses.
- **Requirement (VR):** the tool must run with no manual work and not depend on one category.
- **Model:** 4B Instruct only (D58). Tavily: 370 of 1,000 credits used this month. Browser parked (D69).
- **Later, no rush:** remove `qwen3:4b` Thinking (2.5 GB)? HP datasheet server certificate (D69). A tally of prediction labels.
