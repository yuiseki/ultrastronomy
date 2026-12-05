# ZTFDR-841207100002279: Pan-STARRS1 DR2 single-epoch test

**Result: the preregistered PS1 period-specificity criterion failed.** The candidate remains `unresolved`; novelty remains `insufficiently_checked`.

## Data and analysis

The single MAST PS1 DR2 detection request returned HTTP 200 with 78 rows (106,829 bytes; SHA-256 `81c45be9529aad753831f9ae1156674e621d4b723347da4abafe04bf4008513b`). The raw JSON remains outside Git. Seventy-seven rows fell within the fixed 1-arcsec match and passed S/N and flux checks; one row was outside the positional radius. Retained counts were g=11, r=13, i=28, z=12, y=13. Their time spans ranged from 1,200.7 to 1,775.1 days; median magnitude errors ranged from 0.00664 mag (i) to 0.01750 mag (y).

The frozen frequency family tested P=0.365814 d and its half/double aliases with ±1% controls. The largest combined Δχ² among locked frequencies was 325.52 at 0.731628 d (2P); the largest neighboring control was 270.10. However, 455 of 10,000 within-filter standardized-residual permutations equaled or exceeded the observed maximum, giving the predeclared empirical tail `(455+1)/10001 = 0.04560`, above the required 0.01. The criterion therefore failed. This permutation null assumes exchangeability within filters and does not preserve time-correlated calibration errors.

## Interpretation and limits

The fixed-frequency PS1 fit has some signal at the double-period alias, but it does not pass the predeclared period-specificity threshold. This is not independent confirmation under the stated rule. Nor does the failure reject the ZTF result: the PS1 series is sparse and no injection/recovery test established its sensitivity. PS1 and TESS results together leave the candidate unresolved.

The analysis does not establish novelty, change external-registration state, or make the candidate eligible for ATLAS. It does not claim a new variable star. The result is a single-target pilot and cannot calibrate false-positive behavior for the survey population.

## Reproduction and attribution

The one-shot query, analysis, and frozen choices are in `retrieve.py`, `analyze.py`, and `plan.md`. Request metadata and derived statistics are in `evidence/retrieval.json` and `evidence/analysis.json`; the raw detection response remains outside Git. Sources: [MAST Pan-STARRS API documentation](https://catalogs.mast.stsci.edu/docs/panstarrs.html), [MAST attribution guidance](https://archive.stsci.edu/publishing/mission-acknowledgements), and Chambers et al. (2016), DOI [10.1088/1538-3881/152/1/14](https://doi.org/10.1088/1538-3881/152/1/14).
