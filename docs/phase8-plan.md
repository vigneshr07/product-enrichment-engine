# Phase 8 plan: the tool path and hardening (EARLY DRAFT)

**Moved from Phase 7 to Phase 8 on 2026-12-27 (D140): the route to the goal is Phase 7 now. Where the text below says "Phase 7", read "Phase 8".**

Status: written 2026-12-15 as the Phase 5 hardening draft, moved to Phase 6 the same day (D79), then to Phase 7 on 2026-12-16 when the agent version went first (D99). It waits for the Phase 5 validation result and will be rewritten then: first one path from any product file to a filled file, then the hardening parts below that still make sense.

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

## Open decisions (one at a time)
- Scope and time-box above.
- Assumptions 21, 38 to 41 (`docs/assumptions.md`).
- Conflict rule for the same SKU (C), retry split (D), bad-feed limit (E): VR designs, Claude builds.
- Long pages: trim, split into parts, or a larger context window (rule 17 table before building).
