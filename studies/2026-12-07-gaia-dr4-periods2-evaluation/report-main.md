# periods2 on Gaia DR4 epoch photometry: main experiment report

- Date: 2026-12-07. Plan: `plan-main.md` (committed in `2dc329c` before the main samples were read; not changed). Script: `main.py` (stages `select`, `run`, `summary`; imports `pilot.py`, and the PoC's `analyze.py` unchanged for the comb flag).
- Evidence: `evidence/main-samples.json`, `evidence/main-m1-gaussian-null.jsonl`, `evidence/main-m2-real-null.jsonl`, `evidence/main-m3-injection.jsonl` (a header line, then one source per line, with seeds), `evidence/main-summary.json` (all tables; M4 per reference period with k, n and both bounds; T*).
- Run: local store only, under the memory and CPU limits; about 20 minutes (14,000 `periods2` calls covering 27,000 light curves; the epoch read of 7,140 sources took 13 s). Run by a subagent; checked here by recounting: M2 counts at log10 FAP <= -2 (13 constant, 79 `possible`), the comb coverage, and q for P_ref = 3.494752 d at T = -2 (1 constant and 3 `possible` events; 4.38e-3).

## Result: the support rule is not usable (T* = none)

At T = -2 and at T = -3, q(P_ref) <= 1e-3 holds for 0 of the 111 reference periods. Under the plan no Gaia period counts as independent support.

This outcome was fixed by the plan before any data were read. q is the largest of three upper bounds, one of them from the `possible` set of N = 2,000. With zero events in 2,000 the upper bound is 1.84e-3 (upper end of the two-sided 95 % Clopper-Pearson interval, as `main.py` read "95 % upper bound") or 1.50e-3 (one-sided 95 %); either is above 1e-3. The plan therefore could not succeed whatever the data showed. The plan also did not say which bound it meant; both are recorded and give the same outcome. This is a design error of `plan-main.md`; the result is kept as it is, and the rule is not relaxed here. A separate plan with a defined bound and sample sizes that can meet the condition follows (`plan-validation.md`).

A second defect of the rule: the comb flag (precession comb, |m| <= 6, |n| <= 10, within 0.002 d^-1, as in the PoC) covers every frequency from 0.01 to 0.1247 d^-1 without a gap, that is every period from 8.02 to 100 d. A Gaia period above 8 d is always flagged, so the rule can never support one. 10 of the 111 P_ref lie there (8.248 to 48.765 d).

## M1 and M2: false-alarm rates of `periods2` (k of N; then off the comb)

| Null set | log10 FAP <= -2 | <= -3 | <= -5 |
|---|---|---|---|
| M1 Gaussian (10,000 draws, 2 per source) | 9 (0.09 %); 9 | 0 | 0 |
| M2 `constant` (5,000) | 13 (0.26 %); 4 | 4 (0.08 %); 1 | 1 (0.02 %); 1 |
| M2 `possible` (2,000) | 79 (3.95 %); 37 | 33 (1.65 %); 12 | 7 (0.35 %); 1 |

No light curve reaches -10. Best frequency on the comb: Gaussian 1.0 %, `constant` 3.8 %, `possible` 12.4 %. The nominal FAP is conservative on white noise; real `NON_VARIABLE` light curves exceed it a little, `POSSIBLE` ones much more (they may contain real variables).

## M3: injection and recovery (10,000 sinusoids in 2,000 constant light curves)

Recovered (match or harmonic, log10 FAP <= -2, off the comb): 3,738 (37.4 %). Without the FAP and comb conditions: 6,486 match and 44 harmonic (65.3 %). 591 injected frequencies fall in the `periods2` mask.

| Amplitude / robust scatter | < 0.25 | 0.25-0.5 | 0.5-1 | 1-2 | 2-4 | 4-8 | >= 8 |
|---|---|---|---|---|---|---|---|
| n | 497 | 974 | 1,295 | 1,549 | 1,712 | 1,573 | 2,400 |
| recovered | 0 % | 0 % | 1.2 % | 23.1 % | 54.5 % | 63.0 % | 60.0 % |
| any FAP, comb allowed | 2.0 % | 2.9 % | 13.9 % | 64.3 % | 91.7 % | 94.2 % | 94.4 % |

| Period (d) | 0.1-0.3 | 0.3-1 | 1-3 | 3-10 | 10-30 | 30-100 |
|---|---|---|---|---|---|---|
| recovered | 58.6 % | 59.0 % | 58.6 % | 47.5 % | 0 % | 0 % |
| any FAP, comb allowed | 70.1 % | 69.0 % | 67.9 % | 68.8 % | 56.9 % | 58.9 % |

| Median G | < 13 | 13-15 | 15-16 | 16-17 | 17-18 | 18-19 | 19-20 | >= 20 |
|---|---|---|---|---|---|---|---|---|
| recovered | 67.1 % | 63.4 % | 61.6 % | 51.4 % | 48.8 % | 39.3 % | 32.9 % | 22.2 % |

| G points | 50-60 | 60-70 | 70-80 | 80-100 | 100-150 | >= 150 |
|---|---|---|---|---|---|---|
| recovered | 23.3 % | 36.1 % | 39.0 % | 43.1 % | 49.5 % | 58.9 % |

Recovery levels off near 60 % at large amplitude because every injection above 8 d is on the comb. Below 8 d and above twice the scatter, most signals are found.

## M4: false match per reference period

- No cut: q from 1.8e-3 to 7.2e-2 (median 2.9e-2). Short P_ref are the most exposed: `ZTFDR-702215100044066` (0.102647 d) matches by chance in 674 of 10,000 Gaussian draws, 259 of 5,000 constant and 62 of 2,000 `possible` light curves.
- T = -2: q from 1.84e-3 to 4.38e-3; the worst, with 3 `possible` events each: 3.494752, 3.82326 and 4.287245 d.
- T = -3: q from 1.84e-3 to 3.61e-3; the worst 4.287245 d (2 `possible` events).
- Joint events are observed in the `possible` null at -2 and -3: in that pool, a period match with a low FAP happens by chance for some P_ref at a rate of order 1e-3.

## What this means for the candidates

The 41 "Gaia-consistent" objects of the re-evaluation study are not counted as supported: the rule fixed in `plan-main.md` cannot be met. Their status is unchanged. Whether they count is decided only by the separate plan, with its own samples, applied in its own study.

Credit: ESA/Gaia/DPAC; Gaia Collaboration et al. (2016b, 2026b).
