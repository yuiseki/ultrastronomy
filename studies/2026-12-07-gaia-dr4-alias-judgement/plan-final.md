# Alias mission, phase 2: final evaluation on unused samples

- Date: 2026-12-07. Committed before any light curve or diagnostic of these samples is read. Not changed afterwards. Follows `plan.md` (conditions) and `design.md` (methods frozen in commit `066d7a0`).
- Methods: B0 = `gaia_alias.alias_baseline`; SA = `gaia_alias.SRule(4.0, 0.3, 3.0, missing_astro_ok=True)`; SB = `gaia_alias.SRule(7.206, 0.3, 3.0, missing_astro_ok=True)`, applied through `gaia_alias.alias_s(f_best, diagnostics, rule)` with the source's `SpuriousSignal` row (`phot_g_scanangle_sig24`, `phot_g_corr_ipd`, `phot_g_corr_exf`, `astro_scanangle_sig35`; no row means not accepted).
- Every light curve: G band, PoC row filters, at least 50 G rows, `periods2` unchanged, threshold log10 FAP <= -3.

## Samples (hash prefix `aliasfinal:`)

Rank by `sha256("aliasfinal:" + str(source_id))`; take the first that qualify. Excluded everywhere: every id in `studies/2026-12-07-gaia-dr4-periods2-evaluation/evidence/{pilot,main,validation}-samples.json`, every `design_ids` entry of `evidence/design-diag-probe.json`, every DR4 source within 5" of a candidate position (the pilot's exclusion list). Samples are drawn in the order below and are disjoint.

1. Pooled `constant` (`NON_VARIABLE`), 10,000, all 13 regions; pooled `gaussian`: one Gaussian draw (1.4826 MAD of the source's G magnitudes) on the times of each pooled `constant` source, seed `SeedSequence([20261210, 1, id & 0xffffffff, id >> 32])`.
2. Pooled `possible` (`POSSIBLE`), 10,000.
3. Stratum 01122 `constant`, 10,000 from region 01122.
4. Stratum 01122 `possible`, 7,000 from region 01122, or all qualifying if fewer (fewer than 4,093: condition 5 is not met).
5. Injection hosts: 5,000 `NON_VARIABLE` sources, all regions. Per host three sinusoids added to the real magnitudes, each searched separately: two with period log-uniform in 8 to 100 d, one log-uniform in 0.1 to 8 d; semi-amplitude log-uniform 0.005 to 0.3 mag; phase uniform; seed `SeedSequence([20261210, 3, id & 0xffffffff, id >> 32])`.
6. Positive control: sources of `VariRotationModulation` (`best_rotation_period`), `VariCepheid` (`pf`), `VariLongPeriodVariable` (`1 / model_phot_frequency[1]`), `VariEclipsingBinary` (`1 / frequency`) with that period in 8 to 100 d; up to 2,000 in hash order over the union.

## Quantities

For each light curve: n, best period and frequency, log10 FAP, on the comb, the four diagnostics, and the judgement of B0, SA, SB.

- "Recovered" (injections): best period within 2 % of the injected period (fundamental), log10 FAP <= -3, not judged an alias by the method. Harmonics (1/2, 2) recorded apart.
- Chance match per P_ref (the pilot's 111 `p_ref_list`): light curves with log10 FAP <= -3, not judged an alias by the method, best period a match or harmonic of P_ref; k per null set; match and harmonic also counted apart.

## Adoption conditions (from `plan.md`, unchanged; alpha = 0.05/3; bounds one-sided exact Clopper-Pearson, `ultrastronomy.binomial`)

For a method M in {SA, SB}:

1. Lower bound of M's recovery over the 10,000 long-period injections >= 0.20.
2. c = short-period injections recovered by B0 and not by M; upper bound of c / 5,000 <= 0.02.
3. In each pooled null set (gaussian, constant, possible), b = light curves with log10 FAP <= -3 accepted by M and rejected by B0; upper bound of b / 10,000 <= 1e-3.
4. q_M(P_ref) = largest upper bound over the three pooled null sets; q_M <= 1e-3 for at least 100 of the 111 P_ref.
5. The same in stratum 01122, over its `constant` and `possible` sets; at least 100 of the 111 P_ref.

A method meeting all five is adopted; if both do, the one with the higher long-period recovery point estimate. Otherwise B0 stays. The adoption, if any, is a separate commit that updates `docs/gaia-dr4.md`; applying the rule to candidates is a separate study.

## Reported, not tested

Recovery per band (0.1-0.3, 0.3-1, 1-3, 3-8, 8-20, 20-50, 50-100 d), per amplitude over scatter, median G and number of points, for B0, SA, SB; harmonic recoveries; false-positive rates at -2, -3, -5 per null set and per region; q split into match and harmonic; positive-control recovery (match or harmonic of the published period, at <= -3, not an alias) per class table; fraction of hosts and of null sources each rule accepts.

## Recorded

`final.py`; `evidence/final-samples.json`; `evidence/final-nulls.jsonl`, `evidence/final-injections.jsonl`, `evidence/final-control.jsonl` (one source per line, seeds); `evidence/final-summary.json`; `report-final.md`. Negative results kept. Run under `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Credit: ESA/Gaia/DPAC.
