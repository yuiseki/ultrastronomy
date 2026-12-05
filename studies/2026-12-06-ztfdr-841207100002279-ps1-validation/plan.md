# Preregistered PS1 DR2 single-epoch test: ZTFDR-841207100002279

## Question and fixed target

Test whether Pan-STARRS1 DR2 single-epoch detections near Gaia DR3 1070847187841357696 / ZTFDR-841207100002279 contain recurring photometric structure at the ZTF two-band period family. ZTF r and g periods are 0.365814 d and 0.365802 d. Fixed coordinates are RA=144.8022614°, Dec=+69.0230637°; the candidate has 845 r and 808 g epochs. No PS1 single-epoch rows have been requested or inspected for this target.

## Frozen single query

After this plan and scripts are committed, issue exactly one anonymous GET to the MAST PS1 DR2 `detection` endpoint at the fixed coordinates, radius 0.001°, pagesize 500, timeout 30 s, response cap 10 MB, and no retry. Preserve raw response outside Git at `/Workspaces/tmp/_datasets/ultrastronomy/panstarrs/p555-detection.json`. Commit only query metadata, response length/hash, row counts, and derived evidence. Do not make an alternative query if the request fails.

## Frozen selection and test

Keep detections within 1.0 arcsec of the fixed position, with valid filter, time, positive PSF flux/error, S/N≥5, and finite values. Convert flux to magnitude using the documented MAST convention. Include all positional rows satisfying the rule; do not select an object ID after seeing the response. For each filter with at least eight detections, fit weighted two-harmonic models at the fixed periods 0.365814, 0.182907, and 0.731628 d and their ±1% controls (nine frequencies total). Compare each model with that filter's weighted constant model.

The statistic is the maximum combined Δχ² across eligible filters and the nine frequencies. Estimate a finite-resolution tail from 10,000 within-filter permutations of standardized residuals, retaining the actual observation times and errors; use fixed random seed 555. Report the exceedance count and `(exceedances+1)/10001`. This null assumes exchangeability within each filter and does not model time-correlated calibration errors. Do not search a free period grid or interpret nominal FAP as calibrated.

A positive pilot requires at least 20 retained points overall, at least one filter with 15 points, the maximum at a locked frequency rather than a ±1% control, and an empirical tail ≤0.01. A failure or unclear sensitivity leaves the candidate `unresolved`, not rejected. Even a pass would be exploratory independent-source evidence requiring separate confirmation. This one-object test does not establish novelty, external registration, or ATLAS eligibility.

## Constraints and sources

No other archive is queried in this study. No catalogue submission, algorithm change, or discovery claim is made. PS1-derived data retention follows the repository's data-use review; raw detections remain outside Git. Sources: [MAST Pan-STARRS API documentation](https://catalogs.mast.stsci.edu/docs/panstarrs.html), Chambers et al. (2016), DOI [10.1088/1538-3881/152/1/14](https://doi.org/10.1088/1538-3881/152/1/14).
