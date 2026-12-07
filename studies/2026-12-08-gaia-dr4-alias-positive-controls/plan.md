# External validity of SA with catalogued positive controls

- Date: 2026-12-08. Committed after the yield survey and before any Gaia variability datum, period, `SpuriousSignal` diagnostic or SA judgement of the controls is read. Not changed afterwards.
- Why: the maintainer deferred SA's formal adoption until it is checked on real variables (`studies/2026-12-07-gaia-dr4-alias-judgement/report-final.md`, Decision). The ZTF-only controls of `studies/2026-12-07-gaia-dr4-alias-external-validity/` yielded 3 (that record is kept). Here the controls come from published catalogues whose periods are not from Gaia photometry.
- Unchanged: B0, SA (`SRule(4.0, 0.3, 3.0, missing_astro_ok=True)`) and SB (`SRule(7.206, 0.3, 3.0, missing_astro_ok=True)`) from `gaia_alias`; the adoption conditions E1 and E2 and their bounds from `studies/2026-12-07-gaia-dr4-alias-external-validity/plan.md`.

## Controls (fixed)

The 5,095 controls of tiers A and B in `evidence/yield-controls.jsonl` as committed with this plan (`yield_survey.py`, rules in its docstring): an 8 to 100 d period from ZTF (Chen+ 2020; Hattori+ 2025), ASAS-SN (Jayasinghe+, II/366; Christy+ 2023) or TESS (Hattori+ 2025), ATLAS (Heinze+ 2018) only where another survey agrees; matched to an unblended Gaia DR4 source with proper motion taken into account; at least 50 G epochs; one control per Gaia source; candidates' neighbourhoods and SA's design sample left out. 20 Gaia regions: the 13 of the local store and the 7 of `regions-added.json` (chosen from catalogue counts and file sizes only).

| | controls |
|---|---|
| all | 5,095 |
| tier A (periods agree across two or more surveys) | 124 |
| rotation (`BYDra`, `RSCVN`, `ROT`, Hattori) | 657 (51 in tier A) |
| semi-regular and long-period | 4,259 |
| eclipsing | 135 |

P_ref of a control: the median of its catalogue periods (`p_ref_d`).

## Gaia, per control

`periods2.best_period` on G (PoC row filters). Match: within 2 % of P_ref; harmonic: P_ref/2 or 2 P_ref; recorded apart. Categories: `not_redetected` (no match or harmonic with log10 FAP <= -3); `redetected_off_comb`; `redetected_on_comb` (B0 rejects), then SA and SB accept or reject, with the SA thresholds that are exceeded (or the missing photometric value) recorded.

## Formal adoption (unchanged conditions)

Bounds: one-sided 95 % Clopper-Pearson (`ultrastronomy.binomial`) and a cluster bootstrap over the 20 Gaia regions (10,000 resamples, seed 20261212, 5th percentile); the smaller is used.

- E1: among `redetected_on_comb` controls (N_c, at least 100 or not evaluable), SA's acceptance has lower bound >= 0.30.
- E2: among all controls (N, at least 300 or not evaluable), the fraction re-detected and not judged an alias by SA has lower bound >= 0.10.

SA is formally adopted for independent support only if E1 and E2 hold. A condition that is not evaluable is not met.

Attainability: N = 5,095 meets E2's size; E1 needs a re-detection-on-comb rate of at least 2 % (about 100 of 5,095). Real Gaia rotators re-detected at about 8 % in the alias final evaluation.

## Rotation, stated in advance

The same E1 and E2, with the same bounds, are computed on the 657 rotation controls (N_c needs a re-detection-on-comb rate of about 15 %). They are reported beside the main result and do not decide adoption. If SA is adopted but rotation E1 is not met or not evaluable, the adoption is recorded as not established for rotational variables, which most exploration candidates are, and applying SA to a candidate classed as rotational needs that stated.

## Reported (not tested)

For all controls, for rotation, and for tier A against tier B: category counts per method; by P_ref band (8-15, 15-25.7, 25.7-34.6, 34.6-60, 60-100 d), catalogue type, catalogue family, median G (< 13, 13-15, 15-17, >= 17), G epochs (50-70, 70-90, >= 90) and diagnostic bins (`phot_g_scanangle_sig24` <= 4, 4-7.206, > 7.206, missing; `|corr_ipd|`, `|corr_exf|` <= 0.3, > 0.3; `astro_scanangle_sig35` <= 3, > 3, missing). The width of the bootstrap against the Clopper-Pearson interval as a design effect for clustering by region.

## Not done

No candidate is judged; no support state is promoted. Recorded: `evaluate.py`, `evidence/evaluation.jsonl` (judgements and derived numbers; no Gaia catalogue values), `evidence/summary.json`, `report.md`. Negative results kept. Every run under `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Credit: the five catalogues' authors and VizieR; ESA/Gaia/DPAC.
