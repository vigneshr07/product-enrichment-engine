# Phase 8 plan: the tool path and hardening (EARLY DRAFT)

**Moved from Phase 7 to Phase 8 on 2026-12-27 (D140): the route to the goal is Phase 7 now. Where the text below says "Phase 7", read "Phase 8".**

Status: the two tables below are current (2026-12-29). **Everything from "Goal" on is the draft of 2026-12-15**, written before Phases 6 and 7, and is to be rewritten with VR when Phase 8 opens: first one path from any product file to a filled file, then the hardening parts that still make sense. The backlog and this draft together are more than one phase of work.

## Before any new run: the defects the code review found (2026-12-29)
Four independent reviewers read the code changed after the first cold review; a second reader tried to disprove each finding and confirmed all 32 (a few were found twice). **None of the five that can let a wrong value out occurs in a value run E sent out**, so its result stands. They are not fixed: the fixes change what the tool decides, so they come first in Phase 8, each with a test that fails without it and a free replay on the 85 earlier products.

| Group | What is wrong | Where |
|---|---|---|
| **A wrong value can go out (5)** | A quote cut out of a longer number passes when the page uses a curly inch mark, a space, a bar or a thousands space (127” read as 27") | `enrichment/hosted_judge.py:187` |
| | When the judge gives a number with no unit, our "same number?" check is skipped: a sofa's width can go out as its height | `hosted_judge.py:252` |
| | A proof counts as "about our product" when it shares any one word with the title, such as "inch" or the brand | `hosted_judge.py:204` |
| | "27 kg" taken from "27 kg 600 g", or the low end of a range, is accepted because it stands in the quote | `enrichment/checks.py:65` |
| | A light weight written twice is added up: "0.25 kg 250 g" becomes 0.5 kg | `enrichment/normalize.py:96` |
| **A right value is lost (5)** | A quote with a second, larger number; a size whose unit stands in the label; units in other languages; the light weight again; a first search that failed half way is taken as complete on a restart | `hosted_judge.py:171, 251, 255`, `normalize.py:88`, `validation/run_set.py:75` |
| **Money (2)** | The search-credit ceiling starts from zero at every restart; `--products` does not limit the paid judging step. The 18 dollar stop is not affected | `run_set.py:114, 54` |
| **Report (5)** | A crash when a category has no gradable value; missing products or key cells vanish without a word on some paths | `validation/phase7.py:256, 260, 267, 319` |
| **Tests (10)** | Ten fixes have a test that still passes with the fix removed, or no test, the report's own counting among them | `tests/` |
| **Minor (5)** | Real proofs turned away; a doubled answer blanked; a loose search counted as 2 credits when it can take 3 | `hosted_judge.py`, `validation/round_b.py:61` |

## Backlog moved from Phase 7 (VR, 2026-12-28: "move everything to phase 8")
The live list from now on; nothing was dropped. Details and numbers for each stay in the "Parked or not tried" table of `docs/phase7-plan.md`. Items 6 and 6b are the two causes on our own side. Order: Claude's suggestion, by size; VR has not ordered it yet. Nothing here is started or approved to build.

| # | Item | From | What is known | First step |
|---|---|---|---|---|
| 1 | Send fewer right values to a person | Claude | 71 of 76 values sent to a person in run E were right. VR doubts letting "medium" out, with reason: medium as a whole was 90% right. A pattern seen on two used-up sets, not a rule | A signed test on products nobody has seen |
| 2 | All specifications of the chosen page as a second layer | VR | One page, so no agreement count; names differ between sites | ONE product whose page we hold |
| 3 | Pick list or free text, by kind of field; finer value lists; the page's own words (D164) | VR | "metal" hides aluminum and steel. One general rule, not field by field | VR decides with item 2 in view |
| 4 | Marks for mandatory fields per category | VR | The old tool worked this way | With item 2 |
| 5 | Speed | VR | 40 products took 2 h 11 min: local reading 69 min, downloads and checks about 50 | Discuss the three options; several downloads at once is the cheap one |
| 6 | Text inside a page's scripts, as a fallback only | Claude | Worked on one product (4 of 5 values); 0 to 4 points of coverage | Build with tests, check on products not used up |
| 6b | Downloads that fail on a certificate check | The grading review, 2026-12-29 | 33 in run E, on brand sites that do not refuse us (Ashley, Ralph Lauren, Philips Evnia). Never by switching the check off | Find the cause on ONE site |
| 7 | A second search steered by the hosted model; the model writing the first search | VR, Claude | Gain on run E likely near zero: the pages missed sit on sites that refuse us | ONE product, 1 to 2 search credits |
| 8 | Another search provider for products with no right page | Phase 6b | Not tried | After item 7 |
| 9 | Values a page states that our reading or checks lose | Phase 6b | Run E as shipped: 1 or 2 the judge refused (the grading review counts 1), 1 turned away by our check | Size it again on new products |
| 10 | A network port type | VR's review | A single case | With item 3 |
| 11 | Other providers as the judge (price, terms) | VR | The present judge cost 7.16 dollars in all | Only if cost or quality becomes a problem |
| 12 | The terms for saved page copies | Claude | Copies are test only (D144); needed only before they are ever switched on | Read the terms |
| 13 | A supplier's bulk feed as a second source | Review | Pages fed by hand are ruled out (D167); a bulk feed is a different matter | Only if it comes up |
| 14 | Erase the answer keys from the public git history; an Icecat licence notice | Claude | The keys are out of the current version, still in old commits. Erasing rewrites public history and cannot be undone | VR decides |
| 15 | Owed to VR: the 2-minute stories (Phase 6b and 7), explain-backs, the multi-agent walk-through, a second idempotency example | Claude, VR | The Phase 7 story is set for the next session | |

## Goal
Make the pipeline safe to run unattended on a messy feed: a run can fail, repeat or meet bad rows without losing products, duplicating them or hiding a failure. Accuracy and coverage are **not** the target of this phase; they must stay the same, except where a carry-over fix is measured on purpose (long pages).

## Fixed constraints (rule 17)
Automated with no manual steps, free, within site rules, not category-specific, shippable to someone else.

## Fundamentals (rule 6)
Read before building (about 1 hour in all):
1. Marc Brooker, "Timeouts, retries, and backoff with jitter" (Amazon Builders' Library). Which errors to retry, why waits grow, why random jitter stops every client retrying at the same moment.
2. "Making retries safe with idempotent APIs" (Amazon Builders' Library). A retry is only safe if doing the work twice has the same effect as once.
3. Brandur Leach, "Designing robust and predictable APIs with idempotency" (Stripe blog). Idempotency keys, in a payments setting.
4. SQLite docs, "UPSERT" (`INSERT ... ON CONFLICT DO UPDATE`). One statement that makes a write idempotent.
5. Optional: Kleppmann, *Designing Data-Intensive Applications*, chapter 5, "Handling write conflicts" (last write wins and its cost).

Toy (plain Python and SQLite, no project code), `toys/retry_toy.py`:
- A fake "add stock" service that fails at random (30% timeouts) and sometimes succeeds but loses the reply.
- Run 100 requests three ways: no retries; retries with plain `INSERT`; retries with an idempotency key and upsert.
- Count: requests lost, stock double-counted, final total vs the right total.
- Prediction first (rule 3).

## Scope (proposed, time-boxed to about 3 working days)
| Part | What | Phase topic |
|---|---|---|
| A | Break-it baseline on today's code, before building anything: killed run, same feed twice, duplicate SKU, broken rows, Ollama down mid-run, injected timeouts, too-long page. Count lost, duplicated and silently wrong products. | break it first |
| B | One SQLite store: current values per SKU plus a history row per run; writes by upsert. Replaces "one CSV per run" as the place a SKU's value lives. | idempotency, SQL |
| C | Conflicting updates on the same SKU: a rule for which write wins (VR designs it). | conflicting updates |
| D | Retries for passing faults only (timeout, connection drop, server busy), backoff with jitter, a cap; never for a wrong answer or a too-long page (VR designs the split). | retries |
| E | Bad feed check before a run: required columns, duplicate SKUs with different content, empty names, absurd values; bad rows quarantined with a reason; the run stops if too many are bad (VR sets the limit). | bad supplier feed |
| F | Run report with rates per reason, including a reason for every rejected value (carry-over), and a warning when a rate jumps against the last run. | monitoring |
| G | Reconciliation queries in SQL: every feed SKU has a store row, no orphans, counts by status match the run report. | reconciliation, SQL |
| H | Two carry-overs: long pages (options compared first, rule 17, measured on dev) and the repeating "replayed:" marker (a small idempotency bug). | carry-overs |

## Proposed done criteria (to agree)
1. Break-it suite runs automatically: every planted failure ends with 0 lost products, 0 duplicate rows, and a recorded reason (no silent fallback). Before and after counts reported.
2. Same feed run twice: the store is identical (row count and a checksum of values). Replay output does not change when replayed again.
3. Injected passing faults: all products finish. Permanent faults: retried 0 times.
4. Bad feed: 100% of planted bad rows quarantined with a reason, 0 good rows quarantined.
5. Every rejected value has a reason (0 blanks); the run report lists rejection counts per field and reason.
6. Reconciliation queries return 0 differences on a clean run and find each planted difference.
7. Dev replay through the new store: accuracy and coverage unchanged (0 differences). The long-page fix is measured separately on dev, with a prediction first. Test is not scored in this phase unless VR decides otherwise.
8. Phase story told (rule 13); explain-backs on B, C, D done (rule 12).
9. A results doc `docs/phase8-results.md`: what was reached per category, confidence against accuracy, why the goal numbers stopped where they did with each miss by cause, what would raise them; the README and `docs/status.md` lines updated with it. (Missing from Phase 7's list, so nobody checked for it; VR had to ask.)

## Open decisions (one at a time)
- Scope and time-box above.
- Assumptions 21, 38 to 41 (`docs/assumptions.md`).
- Conflict rule for the same SKU (C), retry split (D), bad-feed limit (E): VR designs, Claude builds.
- Long pages: trim, split into parts, or a larger context window (rule 17 table before building).
