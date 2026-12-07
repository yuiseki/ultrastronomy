# Mission: a period search for Gaia DR4 epoch photometry

- Date: 2026-12-08. Committed before any new method is written or run. The adoption conditions, sample sizes and stopping rules below are fixed here, before the design phase, and are not changed afterwards.
- Why: on 5,095 catalogued 8 to 100 d variables, 86 % gave no Gaia period matching the catalogue at log10 FAP <= -3 (`studies/2026-12-08-gaia-dr4-alias-positive-controls/report.md`). The bottleneck is the period search, before any alias judgement. `periods2` was designed for ZTF, a ground-based survey; its masks remove frequencies Gaia does not need removed.
- Goal: a period search that is scientifically reliable on Gaia DR4, so that periods can be checked across Gaia and ZTF. Relaxing SA's adoption conditions is not a goal: SA's adoption stays deferred and E1, E2 are not changed. `periods2` is not changed; the new search is `src/ultrastronomy/periods_gaia.py`.

## 1. The masks of `periods2`, from first principles (the starting point)

`periods2` searches 0.01 to 10 d^-1 on a grid of step 1/(3 x span) and leaves out (a) frequencies within 0.01 d^-1 of a whole number (zero included) and (b) within 0.005 d^-1 of a whole number plus or minus the lunar frequency 1/29.530589. Both come from observing at night from the ground, in seasons, less near full Moon. Gaia observes from L2: no day and night, no Moon. On a Gaia time span of about 1,950 d the masks remove 3.9 % of the grid; in 8 to 100 d they remove 8.6 %: the whole band 25.71 to 34.51 d and 98.3 to 100 d. In the positive controls, 25.7 to 34.6 d gave 13 re-detections on the comb, 11 of them harmonics.

Gaia's own sampling has other structure: the 6 h spin (4 d^-1 and harmonics), the 106.5 min between the two fields of view (13.5 d^-1, above the range), the 63 d precession (the comb of `docs/gaia-dr4.md`), the year, and groups of transits days apart. Which of these produce false peaks, and whether they belong in the search (masked) or in the alias judgement (flagged after the search), is measured in the design phase. The alias judgement stays where it is: B0, and SA reported.

## 2. Methods compared

- P2: `periods2`, unchanged (baseline).
- G0: `periods_gaia`, the `periods2` periodogram and grid without the day and Moon masks.
- G1, G2: at most two further variants designed in phase 1 from Gaia's sampling (for example a spin-harmonic mask, a lower minimum frequency, a two-harmonic periodogram, or an empirically calibrated false-alarm probability). At most three methods besides P2 reach phase 2.

Every method reports, per light curve, the best period, its false-alarm probability and the best frequency, so that the period-search stage (does the best period match the reference period?) and the alias stage (is it then judged an alias by B0 or SA?) are measured apart.

## 3. Phases

1. Design (exploratory). Data already used: the 5,095 positive controls, the pilot, main and validation nulls, the main injections. For each method: recovery of the controls (match and harmonic counted apart) by type (rotation, semi-regular, eclipsing), P_ref band (with 25.7 to 34.6 d singled out), G and number of epochs; failure analysis of controls not re-detected; false-alarm rates on the nulls; the spectral window of Gaia sampling. A method that changes the grid, the mask or the range gets its FAP threshold re-calibrated on the design nulls: T_M is the least strict of log10 FAP -2, -3, -4, -5 at which, on the design nulls, q(P_ref) <= 1e-3 holds for at least 100 of the 111 reference periods. Output: `design.md`, methods frozen in a named commit.
2. Final evaluation on unused samples (`plan-final.md`, committed before they are read, restating the conditions below).
3. Decision: a method meeting every condition replaces `periods2` for Gaia periods in new studies; existing records are not re-run.

## 4. Final samples (fixed here)

- Nulls: 10,000 `NON_VARIABLE`, 10,000 `POSSIBLE`, and one Gaussian draw on the times of each `NON_VARIABLE` source; never used before (hash prefix `pgfinal:`), at least 50 G epochs, in the local regions.
- Positive controls: catalogued 8 to 100 d variables built by the rules of `studies/2026-12-08-gaia-dr4-alias-positive-controls/yield_survey.py`, in Gaia regions not used so far. At least 1,500 controls, of which at least 300 rotational. The local store has no unused control left, so new regions are needed: they are chosen from catalogue counts and file sizes only, as before (the seven regions added for the controls gave 3,986 controls for 27.2 GB), within the 300 GB allowance, and fetched only once phase 1 shows a method worth testing (stopping rule 1).
- Injections: 2,000 unused `NON_VARIABLE` hosts, 3 sinusoids each (two at 8 to 100 d, one at 0.1 to 8 d), as in the alias mission.

## 5. Adoption conditions (all must hold for a method M; alpha = 0.05/3 in every bound; bounds one-sided exact Clopper-Pearson, `ultrastronomy.binomial`, and for positive controls also a cluster bootstrap over Gaia regions and over catalogue families, the smallest bound used)

1. Real variables, period-search stage: on the unused positive controls, with b controls re-detected (match or harmonic at log10 FAP <= T_M) by M and not by P2 (at its validated -3), and c the reverse, the lower bound of b/(b + c) is above 0.5, and b - c >= 0.02 N.
2. Rotational variables: the same paired comparison on the rotational controls shows b - c >= 0 (M does not lose rotational variables).
3. False positives: in each unused null set (N = 10,000), the light curves with log10 FAP <= T_M not judged an alias by B0, under M, number at most those under P2 at -3 plus k, with the upper bound of k/N <= 1e-3 (k <= 3).
4. Chance period match: q_M(P_ref) <= 1e-3 at T_M, after B0, for at least 100 of the 111 reference periods (largest bound over the three null sets).
5. Injections: recovery of the 0.1 to 8 d injections is not lower than P2's by more than the bound c/N <= 0.02 (c: recovered by P2 and not by M).

Attainability: with N = 10,000, k <= 3 meets condition 3 and k <= 3 per P_ref meets condition 4 (alpha = 0.05/3, `studies/2026-12-07-gaia-dr4-alias-judgement/audit.md`). Condition 1 with N = 1,500: a true gain of 4 % with 6 % discordant pairs gives b + c of about 90 and b/(b + c) of about 0.83, a lower bound near 0.73.

## 6. Stopping rules

1. If in phase 1 no method improves the design re-detection of the controls by at least 2 percentage points (paired) without raising the design false-alarm rate at its T_M above P2's, the mission stops with a negative result; no data is downloaded for phase 2.
2. If the unused-control yield of the regions chosen for phase 2 falls short of 1,500 (or 300 rotational) within 60 GB of new data, phase 2 is not run as a test; the shortfall is reported.
3. A method failing any condition is not adopted; P2 stays.

## 7. Correlation

Positive controls cluster by region (the alias controls showed design effects of 1.3 to 1.8) and by catalogue; the bootstraps above take both. Nulls are one light curve per source; their correlation by region was audited in the alias mission and is reported per region again.

## 8. Meanwhile

Exploration does not stop. Where the calibrated rules already apply (ZTF search under the sequential threshold; Gaia support with `periods2` at log10 FAP <= -3 off the comb, which covers periods below 8 d), work can proceed; `feasibility.md` lists what.

Every run under `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Negative results kept. Credit: ESA/Gaia/DPAC; the catalogues' authors and VizieR.
