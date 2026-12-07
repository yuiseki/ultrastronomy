# periods2 on Gaia DR4 epoch photometry: main experiment and the support rule

- Date: 2026-12-07. Written after `report-pilot.md` and committed before any light curve of the main samples is read. Not changed afterwards.
- Purpose: measure, with samples large enough to state rather than bound it, the probability that `periods2` on Gaia DR4 G-band epoch photometry gives a period matching a ZTF reference period by chance; and fix the rule under which a Gaia period counts as independent-survey support for an exploration candidate. The rule is applied in a separate study with its own plan.
- Data: the local store (`studies/2026-12-07-gaia-dr4-local-store/`). `periods2` unchanged (the pilot showed no defect a new version would fix; no second version is tested here).
- Row filters and magnitudes as in the pilot and the PoC; G band; at least 50 points; match within 2 %, harmonic at P_ref/2 or 2 P_ref; scanning-law comb flag as in the PoC (precession comb within 0.002 d^-1, |m| <= 6, |n| <= 10).

## Samples (hash prefix `main:`)

Rank sources by `sha256("main:" + str(source_id))`; take the first N that are in the definition, have at least 50 G rows after the filters, and are neither in a pilot sample (`evidence/pilot-samples.json`) nor within 5" of a candidate position (the pilot's exclusion list).

- `constant`: `phot_variable_flag = 'NON_VARIABLE'`, N = 5,000.
- `possible`: `phot_variable_flag = 'POSSIBLE'`, N = 2,000.
- `injection`: the first 2,000 of `constant`.

## Experiments

- M1 Gaussian null: each `constant` light curve replaced by Gaussian noise of its robust scatter on its own times, 2 draws (10,000), fixed seed per source.
- M2 real null: `periods2` on the real G magnitudes of `constant` (5,000) and `possible` (2,000).
- M3 injection: 5 sinusoids per `injection` source (10,000), period log-uniform 0.1 to 100 d, semi-amplitude log-uniform 0.005 to 0.3 mag, random phase, fixed seed. Recovery (match or harmonic) with log10 FAP <= -2 and not on the comb, tabulated by amplitude over robust scatter, median G, number of points and period. Used for the expected yield of stage 4, not for the rule.
- M4 false match per reference period: for each P_ref of the 111 candidate ids (the pilot's list) and for each null set (M1, M2 `constant`, M2 `possible`), the fraction of null light curves whose best period is a match or harmonic of P_ref, with log10 FAP <= T and not on the comb, for T in {none, -2, -3}. Reported with the 95 % Clopper-Pearson upper bound.

## The support rule (fixed here)

A candidate's Gaia DR4 G-band result counts as independent-survey support when all hold:

1. the DR4 primary counterpart is within 1.5" of the candidate position and has `periods2` on at least 50 G points;
2. its best period is a match or harmonic of the candidate's P_ref;
3. log10 FAP <= T*, and the best frequency is not flagged on the scanning-law comb;
4. no other DR4 source within 5" shows P_ref in G (attribution);
5. the false-match probability for that P_ref, q(P_ref), is at most 1e-3, where q is the largest of the three 95 % upper bounds of M4 at T* (Gaussian, `constant`, `possible`).

T* is -2 if, at T = -2, q <= 1e-3 holds for at least 90 % of the 111 P_ref; otherwise -3; if neither, the rule is not usable and the result is recorded as such (no support is counted from Gaia). Across the about 110 candidates, q <= 1e-3 keeps the expected number of chance supports below about 0.1.

What the rule does not do: a non-match is not evidence against a candidate (M3 measures how often a real signal is missed). Gaia support is one independent survey; it does not replace a check of the source's identity or of neighbours brighter in ZTF. Novelty and external registration are separate and not touched.

## Recorded

`evidence/main-*.jsonl` per experiment (per-source results, seeds, sample ids), `evidence/main-summary.json` (tables, q(P_ref) per reference, T*), `report-main.md`. Negative results are kept. Run under `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Credit: ESA/Gaia/DPAC.
