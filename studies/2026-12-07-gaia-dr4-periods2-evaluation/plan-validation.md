# periods2 on Gaia DR4: independent validation of the support rule

- Date: 2026-12-07. Written after `report-main.md` and committed before any light curve of this plan's samples is read. Not changed afterwards.
- Why a new plan: `plan-main.md` could not succeed by design. Its `possible` null had N = 2,000, and zero events in 2,000 already give an upper bound above 1e-3 (1.50e-3 one-sided, 1.84e-3 two-sided); and it did not say which bound it meant. Its result (T* = none) stands and is not reinterpreted. This plan measures the same quantity on new, independent samples, with the bound defined and the sample sizes chosen so that the condition can be met.
- Unchanged from `plan-main.md`: the data (local store), `periods2` unchanged, the row filters, the 50-point minimum, match within 2 % and harmonic at P_ref/2 and 2 P_ref, the comb flag of the PoC (`scan_flags(f)["near_precession_comb"]`), the 111 reference periods (the pilot's `p_ref_list`), the support rule's five conditions, the threshold 1e-3, the 90 % requirement and the order -2 then -3. No condition is relaxed.

## The bound (defined)

For one reference period P_ref, one null set and one threshold T, a light curve has the event when, on that same light curve, its best period is a match or harmonic of P_ref, its log10 FAP is at or below T, and its best frequency is not on the comb. No independence between these conditions is assumed; the event is counted directly. With k light curves having the event out of N, the bound is the one-sided 95 % Clopper-Pearson upper confidence bound: the p with P(X <= k | N, p) = 0.05 for X binomial, computed by `ultrastronomy.binomial.clopper_pearson_upper(k, N, alpha=0.05)`. Light curves of different sources are the independent trials; every null set has one light curve per source.

q(P_ref, T) is the largest of the bounds over the three null sets.

## Sample sizes

N = 10,000 in each null set. One-sided 95 % bounds at N = 10,000: k = 0: 3.00e-4; 1: 4.74e-4; 2: 6.29e-4; 3: 7.75e-4; 4: 9.15e-4; 5: 1.05e-3. A reference period meets q <= 1e-3 if no null set has more than 4 events for it. At N = 2,000 no k could; N >= 2,995 is the least for which k = 0 can.

## Samples (hash prefix `validation:`)

Rank sources by `sha256("validation:" + str(source_id))`; take the first N that are in the definition and have at least 50 G rows after the filters, and are not in any pilot or main sample (`evidence/pilot-samples.json`, `evidence/main-samples.json`) nor within 5" of a candidate position (the pilot's exclusion list).

- `constant`: `phot_variable_flag = 'NON_VARIABLE'`, N = 10,000.
- `possible`: `phot_variable_flag = 'POSSIBLE'`, N = 10,000.
- `gaussian`: the times of the 10,000 `constant` sources, magnitudes replaced by Gaussian noise of each source's robust scatter (1.4826 MAD), one draw per source, fixed seed per source.

## Steps

1. Select the samples; record ids, hashes and the qualifying fractions.
2. `periods2` on each light curve (G); record per source: n, best period, best frequency, log10 FAP, comb flag.
3. For each of the 111 P_ref and T in {-2, -3}: k per null set, the three bounds, q. Also recorded for information: T = none, and the counts with the comb allowed.
4. T* = -2 if q(P_ref, -2) <= 1e-3 for at least 90 % of the 111 P_ref (100 or more); otherwise -3 if so at -3; otherwise the rule is not usable and no Gaia support is counted.
5. Also reported: the false-alarm rates at -2, -3 and -5 per null set with their bounds, and the comparison with the main experiment's rates (a check of reproducibility, not an input to T*).

## Known limits, stated before the data

- The comb flag covers every period from 8.02 to 100 d (`report-main.md`). Under this rule a Gaia period above 8 d is never support, whatever T* is. 10 of the 111 P_ref are there. Changing the flag is a different rule and needs its own plan.
- `possible` sources may contain real variables; their events are counted as false matches all the same, which makes q conservative.
- Applying the rule to candidates is a separate study, with its own plan committed before it reads anything new; this plan only decides whether the rule is usable and at which T.

## Recorded

`evidence/validation-samples.json`, `evidence/validation-null.jsonl` (one source per line, all three sets, seeds), `evidence/validation-summary.json` (per P_ref k, N and bounds for each set and T; q; T*), `report-validation.md`. Negative results are kept. Run under `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Credit: ESA/Gaia/DPAC.
