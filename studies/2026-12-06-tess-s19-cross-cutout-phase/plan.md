# Exploratory TESS Sector 19 cross-cutout phase comparison

- **Date:** 2026-12-06.
- **Mode:** Exploratory, post hoc. The common 2.6347872213352788 d component and broad within-cutout response were already observed in the three cutouts; this analysis asks whether their fitted phases also agree. It is not confirmatory and cannot change candidate states.
- **Inputs:** only the three existing Sector 19 11x11 TESSCut ZIPs for p489 (Gaia DR3 `204768441352883968`), p490 (`204779784365334528`), and p492 (`204904574637476096`). No network request and no HATS/ATLAS time series.
- **Fixed measurement:** reuse the previously committed common-period analysis recipe: `QUALITY == 0`, time sorting, split at gaps >0.5 d, local quadratic detrending in a five-day odd window, then an unweighted sine/cosine/intercept fit at 2.6347872213352788 d. Use the same WCS-centered 5x5 pixel region and the remaining outer pixels. Verify each ZIP against its existing retrieval manifest before opening FITS data.
- **Summary:** for center and outer regions, report the circular mean phase and resultant separately for each cutout; report wrapped pairwise phase differences in radians. Do not introduce a pass/fail cutoff, p-value, FAP, period search, or null model. Preserve only compact aggregates, input hashes, and method provenance; do not copy raw data into Git.
- **Interpretation:** small cross-cutout phase differences would be consistent with a common time-locked component, but cannot identify its physical cause; different phases would not disprove all shared-systematic explanations. Cadences and selection are shared, the period was selected after candidate outcomes were seen, and no independent null calibration exists. The ZTF candidates remain `unresolved`; novelty remains `insufficiently_checked`; no ATLAS or external-registration state changes.
- **Resource limit:** run the real-data analysis under `MemoryMax=8G`, `MemorySwapMax=0`, and `CPUQuota=400%`.

This plan and reproduction script are committed before reading the ZIP data for this comparison.
