# Gaia DR4 period search, phase 1: design (exploratory) and the stopping rule

- Date: 2026-12-08. Plan: `plan.md` (`4f5282d`). Code: `src/ultrastronomy/periods_gaia.py` (`8d825f9`). Script: `design.py` (stages `read`, `search`, `summary`). Evidence: `evidence/design-summary.json` (every table), `evidence/design-controls.jsonl`, `evidence/design-nulls.jsonl`, `evidence/design-injections.jsonl` (periods, false-alarm probabilities and classes; SA as a boolean; no Gaia catalogue values).
- Data, all used before: the 5,095 positive controls, the 30,000 validation null light curves, the 2,000 main injection hosts. Methods: P2 (`periods2`), G0 (`periods_gaia.G0`: no day or Moon mask), G0s (G0 plus a mask of 0.01 d^-1 around 4 and 8 d^-1, Gaia's spin).
- Run by a subagent (about 100 minutes). Checks: P2 reproduces the committed validation nulls exactly (30,000 light curves); the regenerated injections equal the committed ones. Recomputed here from the evidence: the paired counts below (b = 111, c = 11) and every match class; recomputed from the store: the P2 and G0 periods of three controls.

## Result: stopping rule 1 is not met; the mission stops

Rule 1 asks for a paired gain of at least 2 percentage points on the design controls, at the method's calibrated threshold, without raising the false-alarm rate after B0 above P2's at -3.

- T_M = -3 for every method (q(P_ref) <= 1e-3 for 111 of 111 reference periods at -3; 82, 89, 89 at -2 for P2, G0, G0s).
- G0 at -3 against P2 at -3: b = 111 re-detected by G0 only, c = 11 by P2 only, gain 100 / 5,095 = 1.96 pp. G0s gives the same control results.
- False alarms after B0 at -3 (gaussian, constant, possible): P2 0, 2, 30; G0 0, 1, 26. Before B0 G0 has more (constant 4 against 3, possible 184 against 160), because it searches frequencies P2 masks; B0 removes them.

1.96 is below 2.00 by two net controls. By the plan, the mission stops with a negative result and nothing is downloaded for phase 2. The margin is one or two stars: the result reads as "about 2 points, not clearly above", and it is recorded as the plan decides.

## What was learnt

- The day and Moon masks of `periods2` are what cost Gaia periods: 98 of G0's 111 gains are in 25.7 to 34.6 d, where P2 re-detects 13 of 537 controls and G0 111. Elsewhere G0 and P2 differ little (8-15 d 160 and 160; 34.6-60 d 246 and 249; 60-100 d 174 and 178; 15-25.7 d 141 and 136). On injections G0 recovers 714 of 1,332 at 20-50 d against 499, and loses no short-period injection (c = 0 of 6,359).
- Gaia's spin shows in the window (median window power at 4 d^-1 about nine times the baseline), but masking it changed no control and no null; it cost 8 injections at 0.1-0.3 d. No spin mask is justified in the search.
- Re-detection is limited by the signal Gaia samples, not by the search. 4,250 controls are re-detected by no method; for 65 % of them the catalogue period's peak ranks below 20th in the G0 periodogram, and their robust scatter is like that of the re-detected ones. Semi-regular variables fail most (3,708 of 4,259); rotational variables 465 of 657. Thresholds looser than -3 would gain controls (G0 at -2: +5 pp) but fail the chance-match calibration (89 of 111).
- Proposals examined and not taken: a two-harmonic periodogram (eclipsing binaries are already found through harmonics; at most 2.6 pp), a lower minimum frequency (no reference period above 100 d), an empirically calibrated FAP (the chance-match condition at -2 fails in `possible` whatever the calibration).

## What stays

`periods2` remains the search for Gaia periods in new studies; `periods_gaia` stays in the code, untested for adoption. The one effect shown, the lunar mask removing 25.7 to 34.6 d, would need a plan of its own scoped to that band. SA's adoption stays deferred; E1 and E2 unchanged.

Credit: ESA/Gaia/DPAC; the catalogues' authors and VizieR.
