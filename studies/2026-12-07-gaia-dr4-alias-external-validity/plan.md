# External validity of SA on real variables with periods established without Gaia

- Date: 2026-12-07. Committed before any light curve is read for this study. Not changed afterwards.
- Why: SA (`gaia_alias.SRule(4.0, 0.3, 3.0, missing_astro_ok=True)`) met every condition of `studies/2026-12-07-gaia-dr4-alias-judgement/plan.md`, but its injections kept each host's `SpuriousSignal` diagnostics from before injection, so the test could not show how a real variable's own signal shapes those diagnostics. On Gaia's own rotation periods SA kept 30 of 1,973. Formal adoption of SA for independent support is deferred until this study (`report-final.md`, Decision). This study is not a rejection of SA.
- Methods compared unchanged: B0 (`gaia_alias.alias_baseline`), SA, SB (`SRule(7.206, 0.3, 3.0, missing_astro_ok=True)`).
- Data: local ZTF DR24 HATS light curves (`tmp/data/hats/ztf_dr24`, 15 partitions) and the local Gaia DR4 store. No external request.

## 1. Positive controls: 8 to 100 d periods established from ZTF alone

Selection never reads a Gaia light curve, a Gaia variability flag or a Gaia period.

- Pool: ZTF r-band light curves (`filterid = 2`, `nepochs >= 100`) in the 15 partitions, rows with `catflags == 0`, ranked by `sha256("extval:" + str(objectid))`. Objects within 5" of a candidate position (the 111 candidates of `studies/2026-12-07-gaia-dr4-candidate-reevaluation/`) are left out.
- Screen (cheap): `band_search.band_peak(t, r_mag, 0.01, 0.125)`; continue if log10 FAP <= -10.
- Established: full `periods2.best_period` on r (>= 100 points) and on g (same object position, `filterid = 1`, >= 50 points, nearest within 1.5"): both best periods in 8 to 100 d, within 1 % of each other, both log10 FAP <= -10; and the r period found again by `band_peak` in each half of the r light curve split at its median time (within 2 %, log10 FAP <= -5 in each half). P_ZTF is the r period. ZTF cannot establish periods within its lunar mask (25.7 to 34.6 d); the controls have none there.
- Gaia counterpart: the nearest DR4 source within 1.5" of the ZTF position (`gaia_dr4.cone`); no other DR4 source within 3" brighter than its G + 2 (ZTF blending); at least 50 G epochs after the PoC row filters. One control per Gaia source (the first in hash order).
- Stop when 1,500 controls with a usable Gaia counterpart are established, or 200,000 light curves have been screened, whichever first. The number reached is reported.

## 2. Gaia, per control

`periods2.best_period` on the G light curve (PoC row filters); match within 2 % of P_ZTF or harmonic (P_ZTF/2, 2 P_ZTF), recorded apart; log10 FAP; on the comb; the four `SpuriousSignal` diagnostics; the judgement of B0, SA, SB. Categories, mutually exclusive:

- `not_redetected`: not (match or harmonic with log10 FAP <= -3);
- `redetected_off_comb`: re-detected and the best frequency off the comb (every method keeps it);
- `redetected_on_comb`: re-detected on the comb (B0 rejects); then SA accepts or rejects, SB accepts or rejects. A rejection is attributed to the diagnostics that exceed SA's thresholds (or a missing photometric value).

## 3. Evaluation and formal adoption conditions (fixed here)

Bounds: one-sided 95 % exact Clopper-Pearson (`ultrastronomy.binomial`), and a cluster bootstrap that resamples whole ZTF partitions (the 15 HEALPix pixels, 10,000 resamples, seed 20261211; the 5th percentile). The smaller of the two lower bounds is used. Only SA is tested (SB failed condition 3 of the final evaluation and is reported only), so no correction across methods.

- E1, real signals on the comb are kept: among `redetected_on_comb` controls (N_c), SA's acceptance fraction has lower bound >= 0.30. The injection test predicted that SA keeps 0.597 of hosts; 0.30 is half of that. Requires N_c >= 100; with fewer, E1 is not evaluable.
- E2, real long periods are recovered: among all controls with a usable Gaia counterpart (N), the fraction re-detected and not judged an alias by SA has lower bound >= 0.10. Requires N >= 300; with fewer, E2 is not evaluable.

SA is formally adopted for independent support only if E1 and E2 both hold (the safety conditions were met in the final evaluation). Otherwise adoption stays deferred and the result is recorded; a condition that is not evaluable is not met. Attainability: with N_c = 100, a true acceptance of 0.45 gives a Clopper-Pearson lower bound near 0.37; with N = 300, a true recovery of 0.15 gives about 0.12.

## 4. Validity of the intervals

- This study: one control per Gaia source. The Clopper-Pearson and cluster-bootstrap bounds are both reported; their ratio of widths is reported as a design effect for spatial correlation.
- The final evaluation of the alias mission (unchanged, re-analysed from its evidence): conditions 1 and 2 again with a bootstrap over hosts (two long and one short injection per host), and conditions 3 to 5 with a bootstrap over regions. Reported beside the original bounds, with whether each condition still holds. The original result stands as recorded.

## 5. Reported (not tested)

For each category and method, counts by: Gaia DR4 class (`phot_variable_best_class`, class-table membership; read after selection, as a description), P_ZTF band (8-15, 15-25.7, 34.6-60, 60-100 d), ZTF r semi-amplitude (sinusoid fit at P_ZTF; < 0.02, 0.02-0.05, 0.05-0.1, 0.1-0.3, > 0.3 mag), median G (< 15, 15-17, 17-19, >= 19), Gaia G points (50-70, 70-90, >= 90), and the diagnostics (`phot_g_scanangle_sig24` <= 4, 4-7.206, > 7.206, missing; `|corr_ipd|` and `|corr_exf|` <= 0.3, > 0.3; `astro_scanangle_sig35` <= 3, > 3, missing).

## Not done

No candidate is re-judged; no support state is promoted. SA may be used meanwhile for exploratory extraction only. Recorded: `controls.py`, `evaluate.py`, `evidence/controls.jsonl` (ZTF-derived values and ids; no Gaia catalogue values), `evidence/evaluation.jsonl` (judgements and derived numbers), `evidence/summary.json`, `report.md`. Negative results kept. Every run under `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Credit: ZTF (Caltech/IPAC) and ESA/Gaia/DPAC.
