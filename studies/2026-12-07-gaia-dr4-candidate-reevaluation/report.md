# Gaia DR4 re-evaluation of every exploration candidate: report

- Date: 2026-12-07. Plan: `plan.md` (committed in `64b3805` before the store was read for these objects). Script: `analyze.py`. Outputs: `evidence/objects.json` (one physical object per line), `evidence/summary.json`. Run twice; byte-identical outputs.
- Data: the local store (`studies/2026-12-07-gaia-dr4-local-store/`), no network request. Inputs read from git: the 111 ids at registry commit `628b8b1`, the committed records at `ae269f7` (the uncommitted p090 changes are not used).
- Nothing in this study changes a scientific state, a novelty status or an external registration. Novelty is updated in a separate commit (below, "What follows").

## Counts

| | |
|---|---|
| ids | 111 |
| physical objects (1.5" single linkage) | 110; one has two ids: `ZTFDR-702215300023357` and `ZTFDR-1742207300014820` (p660), same period, no conflict |
| no position in a committed record | 1: `ZTFDR-415210200007574` (p679 records its period, 0.564526 d, but no position); not matched |
| not in store | 0 |
| no DR4 source within 1.5" | 0 |
| DR4 sources within 5" | 143, of which 141 with epoch photometry |

Primary counterpart, G band (`periods2` unchanged, at least 50 points, as in the PoC):

| G outcome against P_ref | Objects |
|---|---|
| match (within 2%) | 42 |
| harmonic (P_ref/2 or 2 P_ref) | 2 |
| no match | 63 |
| too few points | 2 |

- 41 of the 42 matches are not flagged by the scanning-law test ("Gaia-consistent", listed in `summary.json`). The flagged one is `ZTFDR-702211100001981` (P_ref 23.82 d, Gaia 23.79 d, on the precession comb m=3, n=-2).
- In no object is P_ref shown by a neighbour rather than the primary, or by more than one source within 5".
- A Gaia match is not yet independent support. The false-match rate of `periods2` under Gaia sampling is measured in `studies/2026-12-07-gaia-dr4-periods2-evaluation/`; a criterion is fixed there before it is applied to these objects.
- Repeat of the PoC: for HQ-001 to HQ-005 all 15 source-band rows (points kept, best period, class, FAP, rank at 1/P_ref) are identical to `studies/2026-12-07-gaia-dr4-poc/evidence/analysis.json`.

## Gaia DR4 catalogue values (novelty evidence)

Primary counterparts (109):

| `phot_variable_flag` | best class | Objects |
|---|---|---|
| `VARIABLE` | named class, and a class-table row | 37 |
| `VARIABLE` | named class, no class-table row | 26 |
| `VARIABLE` | none (classifier row present, class empty) | 43 |
| `NON_VARIABLE` | none | 2 (`ZTFDR-702214200020124`, `ZTFDR-702215400012708`) |
| `NOT_AVAILABLE` | none | 1 (`ZTFDR-702215300023357`) |

- 106 of the 109 are flagged `VARIABLE` by Gaia DR4. The `Ovr` classes are `SOLARLIKE` 38, `ECL` 12, `S` 5, `DSCT|SXPHE` 2, `ELL` 1, `WD` 1, none 50 (best class and `Ovr` differ for a few sources; both are in `objects.json`).
- 18 have a DR4 class-table period that agrees with P_ref (13 within 2%, 5 at 2 P_ref, the eclipsing-binary orbital period): listed in `summary.json` (`primary_class_table_period_agrees`). They include HQ-001 (`VariRotationModulation` 0.63194 d), HQ-002 (0.67244 d) and HQ-003 (6.17137 d).
- `SpuriousSignal.phot_g_freq` agrees with P_ref (match or harmonic) for 47 primaries. It is a diagnostic of the dominant frequency, not a published period; it is not counted as `prior_period_or_paper`.

Every one of the 11 `novelty_candidate_ids` of the registry (objects with no prior report in the catalogues searched before) is flagged `VARIABLE` in DR4; HQ-002 and HQ-003 also have an agreeing class-table period. Gaia DR4, public since 2026-12-02, now covers the objects this exploration found.

## Priority objects

- p146 target, Gaia DR3 `4281707018268524928` (`ZTFDR-488212400034592`, P_ref 0.312283 d). DR4 source with the same id at 0.10", G 15.80, BP-RP 2.24. G: 104 points, best 0.312291 d, match, the highest peak; BP (0.11385 d) and RP (0.13752 d) do not match. DR4: `VARIABLE`, score 0.99996, best class `S`; no class table. `phot_g_freq` 3.20217 d^-1 (0.312289 d), FAP -20.25, scan-angle statistic 1.73 (below the threshold). First epoch analysis of this star (the PoC got no rows for it).
- p146 neighbour `4281707018265731072` at 4.62", G 19.91: no match in any band (G 1.24509 d, P_ref ranked 6204th); DR4 `NON_VARIABLE`. P_ref is in the target only.
- p660 `ZTFDR-702215300023357` + `ZTFDR-1742207300014820` (P_ref 0.15448 d): DR4 source `204632999564214400` at 0.04", G 19.47. Only 2 usable G transits, none in BP or RP; `phot_variable_flag` `NOT_AVAILABLE`. Gaia DR4 says nothing about this period. A second DR4 source, `204632999564214531`, lies 0.27" away with no flags row, no epoch photometry and no DR3 match.
- p660 `ZTFDR-702215300026204` (P_ref 0.161547 d): DR4 `204444703900016768` at 0.05", G 18.15. G: 74 points, best 0.16155 d, match (second-highest peak at 1/P_ref); BP and RP do not match. DR4: `VARIABLE`, `ECL` (`Ovr` 0.974); `VariEclipsingBinary` frequency 3.09506 d^-1 (0.32310 d = 2 P_ref) and `VariShortTimescale` 6.19010 d^-1 (0.16155 d). DR4 publishes this as an eclipsing binary with orbital period 2 P_ref.

The p146 and p660 numbers above were recomputed by hand from the store (`epoch_photometry`, `periods2.best_period`, the class tables) and agree with `objects.json`.

## Problems and choices

- "Publishes a variability class" in `analyze.py` counts a classifier row even when its class is empty; 43 of the 106 have no named class. They are counted here as flagged `VARIABLE` only. For novelty, the `VARIABLE` flag is itself the output of Gaia's automated variability classification and is treated as `prior_automated_classification`, as `HUMAN_QUEUE.md` did for HQ-001 to HQ-005.
- Two DR4 sources inside cones (`204632999564214531`, `204766280990061315`) have no `AllSourceFlags` row, no epoch photometry and no probable DR3 match, each about 0.3" from a catalogued source. Not investigated.
- `VariCepheid` has no file for region 630 in the official index; no source fell in that case.
- Positions are compared without proper-motion correction (DR4 epoch 2017.5), as planned.
- Latest scientific state: ties in time are broken by the later file and step; the other states at that time are kept (`other_states_at_same_time`).

## What follows

- Novelty (separate commit): HQ-001, HQ-002 and HQ-003 get `prior_period_or_paper` (a DR4 `VariRotationModulation` period agreeing with ZTF); HQ-004 and HQ-005 stay `prior_automated_classification`. Every other object flagged `VARIABLE` is `prior_automated_classification` as far as DR4 goes.
- Scientific support: after the periods2 evaluation fixes a rule.

Credit: ESA/Gaia/DPAC; Gaia Collaboration et al. (2016b, 2026b).
