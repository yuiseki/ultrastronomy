# Mission: judging Gaia scanning-law aliases better than a uniform exclusion

- Date: 2026-12-07. Committed after `audit.md` and before any experiment of this mission. The conditions below are not changed afterwards; a different condition is a different mission.
- Why: the rule validated in `studies/2026-12-07-gaia-dr4-periods2-evaluation/` excludes every best frequency within 0.002 d^-1 of the precession comb f = (m 5.8 + n)/365.25 (|m| <= 6, |n| <= 10). That comb covers every frequency from 0.01 to 0.1247 d^-1, so a Gaia period from 8.02 to 100 d is never accepted (`report-main.md`: 0 % recovery above 10 d). The mission tests whether per-source information can tell scanning-law artefacts from real signals in that band without raising false positives or chance period matches.
- Nothing in existing records changes: no study, scientific state, novelty or registration. The rule of `report-validation.md` stays in force unless a method here meets every adoption condition; then the new rule is adopted by a separate commit that says so, and applying it to candidates is a separate study with its own plan.

## Methods compared

- B0, baseline: the uniform comb exclusion above (the PoC's `scan_flags(f)["near_precession_comb"]`).
- W, per-source spectral window: from each source's own G times, the spectral window W(f) = |sum_j exp(2 pi i f t_j)|^2 / n^2. A best frequency is judged an alias when it lies on a significant peak of that source's window, or on a window peak shifted from a stronger low-frequency component, instead of on the universal comb.
- S, scan-angle and systematics diagnostics: the source's `SpuriousSignal` values (`phot_g_scanangle_sig24` and the other scan-angle statistics, `phot_g_corr_ipd`, `phot_g_corr_exf`, `phot_g_freq` and its FAP) decide whether a comb frequency is accepted.
- WS: W and S combined.

The exact form and thresholds of W, S and WS are designed in phase 1. At most three methods go to phase 2.

## Phases

1. Design (exploratory). Uses only data already read: the pilot, main and validation nulls and injections, the pilot benchmark, the re-evaluation objects. Methods are implemented as new code with tests, separate from `periods2` and from the PoC script, which stay unchanged. Each method's thresholds are tuned here. Output: `design.md` with the methods frozen (code commit named), and the exploratory numbers marked as such.
2. Final evaluation. `plan-final.md` is committed before its samples are read, naming the frozen methods and the exact sample ids' selection (hash prefix `aliasfinal:`), and restating the conditions below unchanged. Samples exclude every source used by the pilot, main and validation runs and the candidates' 5" neighbourhoods. Report: `report-final.md`.
3. Decision. A method is adopted only if it meets every condition below; if several do, the one with the highest 8 to 100 d recovery point estimate. Otherwise B0 stays and the result is recorded.

## Final samples (fixed here)

- Pooled nulls: `constant` (`NON_VARIABLE`) N = 10,000; `possible` (`POSSIBLE`) N = 10,000; `gaussian`: one Gaussian draw on the times of each `constant` source (10,000). At least 50 G rows. One light curve per source.
- Stratum nulls, region 01122 (75 of the 109 candidate counterparts): `constant` N = 10,000 and `possible` N = 7,000 from that region; if fewer than 7,000 qualifying unused `POSSIBLE` sources exist there, all of them, and if fewer than 4,093 the stratum condition cannot be met and the method is not adopted.
- Injections: 5,000 unused `constant` hosts (pooled). Per host two sinusoids with period log-uniform in 8 to 100 d and one in 0.1 to 8 d (10,000 and 5,000 injections), semi-amplitude log-uniform 0.005 to 0.3 mag, random phase, fixed seed.
- Positive control on real signals: unused sources of `VariRotationModulation`, `VariCepheid`, `VariLongPeriodVariable` and `VariEclipsingBinary` whose published period lies in 8 to 100 d, up to 2,000 by hash order.

Every light curve: G band, row filters of the PoC, `periods2` unchanged, threshold log10 FAP <= -3 (the validated T*).

## Adoption conditions (all must hold for a method M; alpha = 0.05/3 in every bound)

Bounds are one-sided exact Clopper-Pearson (`ultrastronomy.binomial`). "Recovered" means: best period within 2 % of the injected period (fundamental; harmonics recorded apart), log10 FAP <= -3, not judged an alias by the method.

1. Primary, 8 to 100 d recovery: lower bound of M's recovery over the 10,000 long-period injections >= 0.20. (B0 recovers none by construction. With N = 10,000 a true rate of 0.25 gives a lower bound near 0.24; the condition can be met.)
2. No loss at 0.1 to 8 d: among the 5,000 short-period injections, the number recovered by B0 and not by M, c, has upper bound c/5,000 <= 0.02 (attainable: k = 0 gives 8.2e-4).
3. False positives: in each pooled null set, the number of light curves with log10 FAP <= -3 accepted by M and rejected by B0, b, has upper bound b/N <= 1e-3 (at N = 10,000, b <= 3).
4. Chance period match, pooled: q_M(P_ref) <= 1e-3 for at least 100 of the 111 P_ref, where q_M is the largest of the three null sets' upper bounds for light curves with log10 FAP <= -3, accepted by M, best period a match or harmonic of P_ref (at N = 10,000, k <= 3 per set).
5. Chance period match, stratum 01122: the same with the stratum's null sets (at N = 10,000, k <= 3; at N = 7,000, k <= 1).

Each condition is attainable at the stated N (`audit.md`, section 1). If a condition cannot be evaluated (too few sources), it is not met.

## Reported, not tested

Recovery by period band (0.1-0.3, 0.3-1, 1-3, 3-8, 8-20, 20-50, 50-100 d), amplitude over scatter, median G and number of points, for B0 and each method; harmonic recoveries; false-positive rates at -2, -3, -5 per null set and per region; q split into match and harmonic; the positive control's recovery per class table; the fraction of hosts each method discards.

## Not done

No method changes `periods2` itself. No candidate is re-judged here. Nothing is submitted. Negative results are kept. Every run under `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Credit: ESA/Gaia/DPAC.
