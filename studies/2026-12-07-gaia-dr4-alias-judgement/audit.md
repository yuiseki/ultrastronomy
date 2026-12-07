# Audit before the alias mission

- Date: 2026-12-07. Done before any experiment of the mission (`plan.md`), on data already used by the periods2 evaluation (pilot, main, validation), which the mission allows for design. Scripts: `audit_correlation.py`, `audit_counts.py`; outputs `evidence/audit-correlation.json`, `evidence/audit-counts.json`. Bounds: `ultrastronomy.binomial` (one-sided Clopper-Pearson, exact).
- Four questions: are the sample sizes and success conditions mathematically consistent; are observation errors correlated between sources; how many comparisons are made; are match and harmonic kept apart.

## 1. Sample size against success conditions

The one-sided upper bound for k events in N trials is the p with P(X <= k | N, p) = alpha. A condition "bound <= c" can be met only if the bound for k = 0, 1 - alpha^(1/N), is at most c, that is N >= ln(alpha) / ln(1 - c).

| alpha | least N for k = 0 to give <= 1e-3 | largest k allowed at N = 7,000 | at N = 10,000 |
|---|---|---|---|
| 0.05 | 2,995 | 2 | 4 |
| 0.05/3 (three methods, Bonferroni) | 4,093 | 1 | 3 |

`plan-main.md` (N = 2,000) failed this test; `plan-validation.md` (N = 10,000, alpha = 0.05) passed it. Every condition of the mission plan is checked against this table there, and a lower bound (`clopper_pearson_lower`) is used for recovery conditions: a recovery condition "lower bound >= r" can be met only if N is large enough that the bound for k = N exceeds r (alpha^(1/N) >= r), which holds for any N used here.

## 2. Correlation between sources

- Simultaneous residuals: 43,699 pairs of validation `constant` sources within 0.35 deg in the same region, median 51 epochs in the same scan (within 2 minutes). Pearson correlation of normalised residuals: mean 0.0166 (median 0.0141; 3.23 % of pairs above 0.3). Control with simultaneity broken: mean -0.0008 (2.14 % above 0.3). There is a common mode between sources observed in the same scan; it is small on average (about 0.017) with a tail of correlated pairs.
- Clustering of false alarms by region (validation, log10 FAP <= -3): `constant` 3 events, no evidence of clustering (permutation p = 0.53, little power). `possible` 160 events, strongly clustered (chi-square 189 on 13 regions, permutation p = 0.0005): 47 of 786 in region 131 (6.0 %), 39 of 1,000 in 432, 19 of 598 in A223, against 5 of 2,461 in 71231 and 0 of 468 in 7002232. Whether this comes from the scanning law (sampling differs with ecliptic latitude) or from the mix of real variables among `POSSIBLE` sources is not known.
- Consequence: a bound computed on a pooled sample assumes exchangeable, independent light curves; the pooled rate is an average over a region mix that differs from the candidates' (75 of the 109 candidate counterparts are in region 01122, which holds 6 % of the validation nulls). The mission (a) samples nulls with at most one light curve per source, (b) reports every rate per region, and (c) makes the chance-match condition hold both pooled and in the candidates' main stratum, region 01122, sampled to its own size.
- Capacity of that stratum: region 01122 has 21,545 `POSSIBLE` sources with epoch photometry; at the validation's qualifying fraction (41 %) about 8,800 have 50 G rows, of which about 1,000 are already used. A stratum sample of 7,000 is possible; at alpha = 0.05/3 it allows at most 1 event per reference period.

## 3. Multiple comparisons

- Methods: at most three candidate methods besides the baseline reach the final evaluation. Each bound in an adoption condition uses alpha = 0.05/3, so the chance that any non-qualifying method is adopted through a lucky draw is at most 5 % (Bonferroni over methods). A method must meet all of its conditions (an intersection; no further correction).
- Reference periods: the condition "q <= 1e-3 for at least 90 % of the 111 P_ref" is a fraction of per-period bounds, not a simultaneous statement. What it controls is stated as such: if each of about 110 candidates is judged with q <= 1e-3, the expected number of chance supports is at most about 0.11.
- Period bands, null sets and thresholds: one primary endpoint (recovery at 8 to 100 d) and one threshold (log10 FAP <= -3, the validated T*). Other bands and thresholds are reported, not tested.

## 4. Match and harmonic

At log10 FAP <= -3 off the comb (validation nulls), q <= 1e-3 holds for all 111 P_ref whether only matches (q max 6.3e-4), only harmonics (7.8e-4) or either (7.8e-4, the rule's union) are counted. The harmonic window (P_ref/2 and 2 P_ref) is twice as wide in the number of target periods as the match window, and an eclipsing binary normally appears at P_ref/2. The mission keeps them apart: recovery counts the injected fundamental only (a harmonic is recorded separately); chance-match rates are reported for match, harmonic and either, and conditions use the rule's union, as validated.

## 5. A limit found while auditing

`SpuriousSignal` (scan-angle and systematics diagnostics: `phot_g_scanangle_sig24`, `phot_g_corr_ipd`, `phot_g_corr_exf`, others) has a row for every validation null source; `phot_g_scanangle_sig24` is present for 84 % of `constant` and 90 % of `possible`. These values were computed by Gaia from the real light curve. In an injection test they describe the host, not the injected signal: they can show how many hosts a method discards, not whether a method would discard a real periodic signal. The mission therefore adds a positive control on real signals: Gaia's own published periods from 8 to 100 d.
