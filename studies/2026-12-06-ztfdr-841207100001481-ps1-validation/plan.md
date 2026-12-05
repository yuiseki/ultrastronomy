# ZTFDR-841207100001481: Pan-STARRS1 DR2 single-epoch validation

**Mode:** prospective independent-observatory test of an unresolved exploratory ZTF signal. The p553 result, PS1 DR2 mean-catalog match, and inconclusive TESS Sector 14 report were inspected before this plan. No PS1 single-epoch rows have been requested or inspected. Novelty remains `insufficiently_checked`; this study makes no ATLAS request.

## Fixed target and question

- ZTF DR24: `ZTFDR-841207100001481`; Gaia DR3: `1070861103535409280`; PS1 DR2 mean `objID=190941442073612429`.
- Fixed position: RA `144.2073364°`, Dec `+69.1180801°`; PS1 mean catalogue reports 68 detections and mean PSF magnitudes g=18.813, r=17.968, i=17.617.
- Locked discovery period: `P=0.740389 d` in ZTF r and `0.740456 d` in ZTF g. Test only the fixed period and its 1/2 and 2× aliases: `0.740389`, `0.3701945`, and `1.480778 d`, together with fixed ±1% neighboring-period controls around each (nine frequencies total).
- **Question:** do the independent PS1 single-epoch detections of the positional counterpart support one of the fixed ZTF periods?

## Frozen query and retention

After this plan and the two scripts are committed, make exactly one anonymous GET to the official MAST Pan-STARRS DR2 `detection` endpoint, centered on the fixed coordinates with radius `0.001°` and `pagesize=500`. Timeout 30 seconds, response limit 10 MB, no retry or alternate query. Keep the raw response outside Git at `/Workspaces/tmp/_datasets/ultrastronomy/panstarrs/p553-detection.json`. Commit only query parameters, UTC, response status/length/SHA-256, row counts, and derived results. Retain PS1-derived data only as allowed by the repository's data-use review; include the PS1 acknowledgement and Chambers et al. (2016) citation in the report.

## Frozen photometry and decision rule

1. Decode the API response using its returned column metadata. Keep only rows with PS1 `objID=190941442073612429`, positional separation ≤1.0 arcsec from the fixed coordinate, valid filter/time/flux/error, positive flux and error, and `psfFlux/psfFluxErr ≥ 5`. Convert flux to magnitude using the MAST PS1 convention. Record exclusions and counts by filter. No post-query change to radius, source ID, or quality threshold.
2. For each filter with at least 8 retained detections, fit a weighted two-harmonic model at each of the nine fixed frequencies and compare its χ² with the per-filter constant model. Do not scan an unrestricted period grid or interpret a nominal periodogram FAP.
3. The statistic is the largest sum of per-filter Δχ² across the nine frequencies, using filters with at least 8 retained rows. Estimate a finite-resolution permutation tail with 10,000 shuffles of standardized residuals independently within each filter, keeping observation times and errors fixed; for each shuffle, take the maximum across the same nine frequencies. Report `(exceedances+1)/10001`. State that this null assumes exchangeable residuals within filters and does not model time-correlated calibration error.
4. Record per-filter counts, time spans, median uncertainty, fitted amplitudes and Δχ². A positive result requires at least 20 retained measurements overall, at least one filter with 15 or more rows, the maximum fit statistic at a locked period/harmonic rather than its paired ±1% controls, and empirical permutation tail ≤0.01. This is evidence for recurring PS1 flux at the matched counterpart; it does not by itself establish full catalogue novelty or external registration.
5. If criteria fail or sensitivity is unclear, retain scientific state `unresolved`; do not reject. Because this is a single-object pilot and residual exchangeability is uncertain, even a pass is recorded as exploratory independent-source evidence and requires a separately frozen confirmatory test before a discovery claim. Novelty, ATLAS queue state, external registration, and human-work state do not change here.

## Limits

The query cone may include unrelated PS1 detections; only the fixed mean-catalog object and 1-arcsec positional match enter analysis. Sparse cadence and same-night/systematic correlations can limit the permutation interpretation. No algorithm changes, catalogue submissions, or discovery claims are part of this study.

Sources: [MAST Pan-STARRS catalog API documentation](https://catalogs.mast.stsci.edu/docs/panstarrs.html), Chambers et al. (2016), DOI [10.1088/1538-3881/152/1/14](https://doi.org/10.1088/1538-3881/152/1/14).
