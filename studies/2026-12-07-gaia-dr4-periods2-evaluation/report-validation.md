# periods2 on Gaia DR4: independent validation of the support rule, report

- Date: 2026-12-07. Plan: `plan-validation.md` (committed in `5765ec3` before its samples were read; not changed). Script: `validation.py` (stages `select`, `run`, `summary`; reuses `pilot.py`, `main.py` and the PoC's comb flag unchanged; bounds from `ultrastronomy.binomial.clopper_pearson_upper(k, N, alpha=0.05)`).
- Evidence: `evidence/validation-samples.json`, `evidence/validation-null.jsonl` (one source per line; a constant line holds its real and its Gaussian result and the seed), `evidence/validation-summary.json`.
- Run: local store only, under the memory and CPU limits; about 22 minutes (20,000 `periods2` calls covering 30,000 light curves). Run by a subagent; the count of reference periods meeting the condition at -2 and -3 was recomputed here independently from `validation-null.jsonl` (94 and 111).
- No deviation from the plan.

## Samples

10,000 each of `constant` (`NON_VARIABLE`; 69.2 % of hash-ranked ids qualify), `possible` (`POSSIBLE`; 41.4 %) and `gaussian` (one draw on the times of each `constant` source). None is a pilot id (951), a main id (7,000) or a candidate neighbour (143).

## Result: the rule is usable at T* = -3

| T | P_ref with q <= 1e-3 (of 111) | q median | q max |
|---|---|---|---|
| none | 5 | 2.4e-2 | 6.6e-2 |
| -2 | 94 (84.7 %; 100 needed) | 4.74e-4 | 1.44e-3 |
| -3 | 111 | 3.0e-4 | 7.75e-4 |

T = -2 fails; T = -3 holds for every reference period, so by step 4 T* = -3.

- At -2, the 17 failing P_ref (1.6 to 12 d) fail through the `possible` set alone (5 to 8 events). Two above 8 d (11.19, 11.85 d) fail through their half-period harmonics near 5.6 to 5.9 d, which are off the comb.
- At -3, the narrowest margins are 3 `possible` events (q 7.75e-4) for 2.537382, 2.679229 and 4.507936 d, against the 4 allowed. The margin is small; `possible` carries most of the risk.
- Without a cut, the shortest P_ref match by chance in up to 6.6 % of null light curves (0.102647 d).

## False-alarm rates (k of 10,000, one-sided 95 % upper bound), with the main experiment

| Set | T | all | off comb | main (all; off comb) |
|---|---|---|---|---|
| gaussian | -2 | 9, <= 1.57e-3 | 9 | 9 of 10,000; 9 |
| gaussian | -3 | 0, <= 3.0e-4 | 0 | 0; 0 |
| constant | -2 | 15, <= 2.31e-3 | 10 | 13 of 5,000; 4 |
| constant | -3 | 3, <= 7.75e-4 | 2 | 4 of 5,000; 1 |
| constant | -5 | 0, <= 3.0e-4 | 0 | 1 of 5,000; 1 |
| possible | -2 | 325, <= 3.56e-2 | 100 | 79 of 2,000; 37 |
| possible | -3 | 160, <= 1.82e-2 | 30 | 33 of 2,000; 12 |
| possible | -5 | 33, <= 4.41e-3 | 2 | 7 of 2,000; 1 |

Best frequency on the comb: gaussian 0.95 %, constant 3.77 %, possible 14.0 % (main 1.0, 3.8, 12.4 %). The rates repeat the main experiment within the counting noise.

## The rule as it now stands

A Gaia DR4 G-band result counts as independent-survey support for a candidate when: the primary counterpart lies within 1.5" with at least 50 G points; its best period is a match or harmonic of P_ref; log10 FAP <= -3 and not on the comb; no other source within 5" shows P_ref in G; and q(P_ref, -3) <= 1e-3 (true for all 111 reference periods measured here).

Limits, as stated in the plan: a fundamental period above 8 d is always on the comb and never counts; the bounds treat light curves of different sources as independent, which is audited in the alias mission that follows; `possible` sources may hold real variables, so q is conservative. Applying the rule to the candidates is a separate study with its own plan.

Credit: ESA/Gaia/DPAC; Gaia Collaboration et al. (2016b, 2026b).
