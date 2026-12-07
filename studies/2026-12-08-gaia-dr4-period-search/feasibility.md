# What exploration can go on while the Gaia period search is developed

- Date: 2026-12-08. A sorting of work by the rules already calibrated; no data read for it. Each item still needs its own plan committed before its data.

## Calibrated rules in force

- ZTF search: `periods2` with the sequential threshold of the exploration registry (`docs/research-workflow.md`, "Many stars, one threshold").
- Gaia as independent support (`studies/2026-12-07-gaia-dr4-periods2-evaluation/report-validation.md`): `periods2` on Gaia G, at least 50 points, match or harmonic of the ZTF period, log10 FAP <= -3, best frequency off the precession comb (B0), no other source within 5" showing the period, q(P_ref) <= 1e-3. Validated for the 111 reference periods of the candidates. B0 covers every frequency from 0.01 to 0.1247 d^-1, so in practice it applies to periods below 8.02 d, and not within 1 % of the frequencies `periods2` masks (near 1, 1/2, 1/3 ... d and the lunar sidebands).
- SA: exploratory use only; no support counted on it.

## Can proceed now

1. ZTF exploration of new patches, as before. Unchanged by this mission.
2. Applying the validated Gaia rule to the existing candidates with P_ref below 8 d: the re-evaluation study listed 41 objects whose G-band period matches ZTF off the comb at any FAP; the rule (with T* = -3 and q per P_ref) decides which count as independent support. It needs a plan of its own, committed before it is applied; it would be the first change of scientific state from Gaia. Novelty is unaffected (most are already listed by Gaia DR4).
3. A Gaia-led search for short periods (below 8 d) in the explored sky, verified with ZTF (the "Gaia detection, ZTF verification" route of the cross-survey comparison): the Gaia side uses the calibrated rule, the ZTF side the frozen search on its own data, so the verification is independent. Its pool is the `POSSIBLE` and `NON_VARIABLE` sources (Gaia `VARIABLE` sources already carry a prior classification). A plan must fix the sample, the ZTF matching and a false-match rate before it is run.

## Waits for this mission

- Gaia support for periods from 8 to 100 d (B0 excludes them; SA is not adopted).
- Any Gaia support relying on a search other than `periods2`.
- Recovery claims for semi-regular variables in Gaia.
