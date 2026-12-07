# External validity of SA with catalogued positive controls: report

- Date: 2026-12-08. Plan: `plan.md` (committed in `7059dfb` after the yield survey and before any Gaia variability datum, period, diagnostic or SA judgement of the controls was read; not changed). Scripts: `yield_survey.py`, `region_yield.py`, `evaluate.py`. Evidence: `evidence/yield-controls.jsonl`, `evidence/yield-survey.json`, `evidence/region-yield.json`, `evidence/store-status-added.json`, `evidence/evaluation.jsonl` (judgements, derived numbers, diagnostic bins; no Gaia catalogue values), `evidence/summary.json`.
- Run: local data only, under the memory and CPU limits; about 5 minutes. Run by a subagent. Recomputed here from `evaluation.jsonl` with `gaia_alias` and `binomial`: N, N_c and both numerators for all controls and for rotation, and both Clopper-Pearson bounds; they agree.

## Controls

5,095 stars with an 8 to 100 d period from ZTF, ASAS-SN or TESS catalogues (ATLAS only where another survey agrees), matched to unblended Gaia DR4 sources with proper motion taken into account, in 20 Gaia regions: 124 with periods agreeing across surveys (tier A), 657 rotational variables, 4,259 semi-regular or long-period variables, 135 eclipsing binaries. Before the plan, ATLAS-only periods were left out (they crowd 20 to 32 d, a likely lunar-month systematic), and seven Gaia regions (27.2 GB) were added, chosen from catalogue counts and file sizes only, so that E1's sample could be reached.

## Result: E1 holds, E2 fails; formal adoption stays deferred

| | Condition | k / N | Rate | Clopper-Pearson lower | Region bootstrap lower | Used | Result |
|---|---|---|---|---|---|---|---|
| All controls (decides) | E1: SA keeps real signals on the comb (>= 0.30) | 302 / 704 | 0.429 | 0.398 | 0.386 | 0.386 | met |
| | E2: SA recovers real long periods (>= 0.10) | 332 / 5,095 | 0.065 | 0.060 | 0.057 | 0.057 | not met |
| Rotation (reported) | E1 | 76 / 179 | 0.425 | 0.362 | 0.342 | 0.342 | met |
| | E2 | 79 / 657 | 0.120 | 0.0999 | 0.084 | 0.084 | not met |

By the plan, SA is not formally adopted; adoption stays deferred.

## Where the controls are lost

| | n | not re-detected | re-detected off the comb | re-detected on the comb | SA keeps (on comb) | SB keeps (on comb) |
|---|---|---|---|---|---|---|
| All | 5,095 | 4,361 | 30 | 704 | 302 | 419 |
| Rotation | 657 | 475 | 3 | 179 | 76 | 100 |
| Tier A | 124 | 65 | 0 | 59 | 20 | 31 |

- E2 fails at the re-detection step, not at SA: 86 % of the controls give no Gaia period matching the catalogue period (or its half or double) at log10 FAP <= -3. Semi-regular and long-period variables, 84 % of the controls, are re-detected at 11 %; rotational variables at 28 %; eclipsing binaries at 49 % (mostly as harmonics). Of the controls Gaia does re-detect on the comb, SA keeps 43 % (rotation 42 %), against the injection test's 60 % of hosts.
- SA's rejections of re-detected real signals (402): `phot_g_scanangle_sig24` above 4 in 254 (alone in 127), `|phot_g_corr_ipd|` above 0.3 in 123, `astro_scanangle_sig35` above 3 in 102, `|phot_g_corr_exf|` above 0.3 in 67, `sig24` missing in 32. Real variables do raise Gaia's scan-angle statistics: the reading of the deferral was right, and E1 measures how much.
- Every on-comb control with `sig24` between 4 and 7.206 (223) is rejected by SA and kept by SB; SB keeps 419 of 704 (reported only; SB failed the final evaluation's false-positive condition).
- 25.7 to 34.6 d: 13 re-detections on the comb, 11 of them harmonics. `periods2` masks frequencies near the lunar month, which Gaia does not need; a fundamental there cannot be found.
- Clustering: the region bootstrap is 1.3 to 1.8 times wider than Clopper-Pearson; using the smaller bound was necessary.
- Tier A (59 re-detected on the comb, 124 in all) is below the minimum sizes and not evaluable on its own.

## What it means

- For SA's own judgement, the evidence now comes from real variables: when Gaia re-detects a real 8 to 100 d period on the comb, SA keeps between about 39 % and 43 % of them (rotational variables: 34 % to 42 %), and it rejected none of the false-positive or chance-match conditions of the final evaluation.
- E2 as fixed asks for overall recovery, which is limited first by whether `periods2` on 50 to 100 Gaia epochs finds a catalogued long period at all. That limit belongs to the Gaia data and the search, not to SA. Whether to revise the adoption conditions is a decision for a new plan; the conditions are not changed here.

Credit: Christy et al. (2023), Chen et al. (2020), Jayasinghe et al. (2018-2020), Heinze et al. (2018), Hattori et al. (2025), via VizieR (Ochsenbein et al. 2000); ESA/Gaia/DPAC.
