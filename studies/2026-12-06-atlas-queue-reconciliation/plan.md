# ATLAS queue reconciliation — retrospective plan

**Status:** retrospective audit. The queue and earlier snapshots had already been inspected before this plan was written. This plan therefore records the fixed recount to be repeated, not a prospective analysis.

## Question

What are the current lifecycle-state and scientific-verdict counts in the canonical `studies/atlas-job-queue.json`, and how do they compare with the dated 2026-12-05 snapshot (5 supported, 3 unresolved, 2 queued) and the separate high-novelty candidate subset?

## Fixed method

1. Read only the canonical queue JSON and the committed snapshot evidence named in the report.
2. Count `status` values independently of `verdict` values. Count verdicts only among jobs whose status is `validated`.
3. Report identifiers for any jobs that changed lifecycle state since the earlier snapshot, comparing with the committed `atlas-queue-count.json` and `atlas-queue-count-after-validation.json` records.
4. Treat the high-novelty cohort as a separate crosswalk, not as the queue total. Do not edit historical snapshots or candidate records.
5. Update only the current README summary and add a dated reconciliation section to the audit report. Preserve the earlier count as historical evidence.

## Limits

This is a queue bookkeeping audit only. It does not reassess scientific validity, novelty, external registration, or human review, and it makes no ATLAS requests. It cannot establish that any candidate is a new variable star.
