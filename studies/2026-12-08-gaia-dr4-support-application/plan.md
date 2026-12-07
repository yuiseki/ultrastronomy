# Applying the validated Gaia DR4 support rule to the exploration candidates

- Date: 2026-12-08. Committed before the rule is applied. Exploratory: the candidates' Gaia periods were computed and read in `studies/2026-12-07-gaia-dr4-candidate-reevaluation/` (commit `0b44e37`) before the rule was fixed (`studies/2026-12-07-gaia-dr4-periods2-evaluation/plan-validation.md`, `5765ec3`; validated in `report-validation.md`, `f166017`). The rule's threshold and chance-match bound were set on null samples only, but the person who fixed it had seen the candidates' results; by `docs/discovery.md` an exploratory `independently_supported` is a reason to run a confirmatory check, not a substitute for one.
- No new data is read. The inputs are the committed `evidence/objects.json` of the re-evaluation study and `evidence/validation-summary.json` of the validation study.

## The rule (from `report-validation.md`, unchanged)

A candidate's Gaia DR4 G-band result counts as independent-survey support when all hold:

1. the DR4 primary counterpart is within 1.5" of the candidate position and its G light curve has at least 50 points after the row filters;
2. its `periods2` best period is a match (within 2 %) or a harmonic (P_ref/2, 2 P_ref) of the candidate's P_ref;
3. its log10 FAP is at most -3 and its best frequency is not on the precession comb (B0, `near_precession_comb`);
4. no other DR4 source within 5" shows P_ref in G (`attribution.more_than_one_source_shows_p_ref` false and the only source showing it is the primary);
5. q(P_ref) at -3 in the validation is at most 1e-3 (`validation-summary.json`).

## What changes

- A candidate whose latest scientific state is `unresolved` or `candidate` and which meets all five moves to `independently_supported`, in this study's `candidates.json`, marked exploratory, with the Gaia DR4 evidence and its URL. Its earlier history is copied from the record that holds it.
- A candidate already `independently_supported` keeps its state; the Gaia result is added to this study's evidence only.
- A candidate that does not meet the rule keeps its state: a Gaia non-match is not evidence against a ZTF period (`report-main.md`: about a third of injected signals are missed). Nothing is rejected here.
- Novelty and external registration are not changed. Nothing is submitted.

## Recorded

`apply.py`, `evidence/application.json` (per object: each condition and the result), `candidates.json`, `report.md`; `HUMAN_QUEUE.md` only if an object in it changes state.
