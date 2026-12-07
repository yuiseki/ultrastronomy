# Alias mission, phase 1: design (exploratory)

- Date: 2026-12-07. Plan: `plan.md`. Everything here uses data already read by the periods2 evaluation (validation nulls, main injections) and a design sample of real variables; it is exploratory and decides nothing. The final evaluation (`plan-final.md`) uses unused samples.
- Code: `src/ultrastronomy/gaia_alias.py` (tests `tests/test_gaia_alias.py`; the baseline equals the PoC's comb flag on a dense grid). Scripts and outputs: `design_window_probe.py`, `design_diag_probe.py`, `design_s_thresholds.py`, `design_s_combined.py`, `design_evaluate.py`, `evidence/design-*.json`.

## W: the source's own spectral window (negative)

For the 131 validation null light curves with log10 FAP <= -3 on the comb (130 `possible`, 1 `constant`) and for the 1,764 main injections at 8 to 100 d recovered as a match at <= -3, the window W(f_best) = |sum exp(2 pi i f t)|^2 / n^2 from the source's own times: medians 0.029 (null) and 0.032 (injections); percentile within 0.01 to 0.125 d^-1, medians 0.49 and 0.51. The false alarms do not sit on peaks of their own window; the window at the best frequency does not separate them from real long periods. W is not sent to the final evaluation, and neither is WS.

## S: Gaia's scan-angle and systematics diagnostics (positive)

Medians, null comb false alarms against real variables with published 8 to 100 d periods (design sample by `sha256("design:" + id)`, excluded from the final samples):

| | null false alarms (131) | LPV (600) | rotation (600) | EB (266) |
|---|---|---|---|---|
| `phot_g_scanangle_sig24` | 22.9 | 3.3 | 5.4 | 2.6 |
| `phot_g_corr_ipd` | -0.70 | 0.00 | -0.04 | 0.00 |
| `phot_g_corr_exf` | 0.77 | 0.10 | 0.24 | 0.10 |
| `astro_scanangle_sig35` | 14.0 | 2.0 | 2.5 | 2.4 |

The false alarms correlate with the scan angle, the image parameters and the calibration; real variables mostly do not. The separation is not complete: the strictest thresholds tried still accept 2 or 3 of the 131 (all `possible` sources, which may themselves be variable).

The rule: a comb frequency is accepted when `phot_g_scanangle_sig24 <= s`, `|phot_g_corr_ipd| <= c`, `|phot_g_corr_exf| <= c` and `astro_scanangle_sig35 <= a`; a missing photometric value rejects. Requiring the astrometric value rejected about 440 of the 1,764 recovered long injections only because it was missing; letting a missing astrometric value pass raised the long-period recovery without adding a false alarm on these data.

## The adoption conditions estimated on design data (alpha = 0.05/3, log10 FAP <= -3)

| Method | 1: long recovery, lower bound (>= 0.20) | 2: short lost (k) | 3: b in gaussian / constant / possible (<= 3 each) | 4: P_ref passing (>= 100) |
|---|---|---|---|---|
| B0 | 0.0001 | 0 | 0 / 0 / 0 | 111 |
| S(4, 0.3, 3) | 0.188 | 0 | 0 / 0 / 2 | 111 |
| S(7.206, 0.3, 3) | 0.197 | 0 | 0 / 1 / 2 | 111 |
| S(7.206, 0.5, 4) | 0.270 | 0 | 0 / 1 / 7 | 110 |
| S(4, 0.3, 3), astrometric may be missing | 0.266 | 0 | 0 / 0 / 2 | 111 |
| S(7.206, 0.3, 3), astrometric may be missing | 0.280 | 0 | 0 / 1 / 3 | 111 |

Condition 5 (region 01122) cannot be estimated here (about 620 design nulls per set there). The injection hosts' diagnostics describe the host, not the injected signal (`audit.md`, section 5); the positive control on real variables is part of the final report.

## Frozen for the final evaluation

- SA = `SRule(sig24_max=4.0, corr_max=0.3, astro_sig35_max=3.0, missing_astro_ok=True)`
- SB = `SRule(sig24_max=7.206, corr_max=0.3, astro_sig35_max=3.0, missing_astro_ok=True)`

Two methods, not three; the plan's alpha = 0.05/3 is kept unchanged (it is then conservative). If both meet every condition, the one with the higher long-period recovery is adopted (plan, phase 3). The design margins are small (condition 3 in `possible`: 2 and 3 against 3 allowed), so either may fail.
