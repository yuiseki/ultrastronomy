# Exploratory Discovery Plan: Patch `hats-n5-7832-p014`

- **Date**: `2026-12-02`
- **Mode**: Exploratory Discovery (`exploratory: true`); this patch was selected after seeing earlier exploration results.
- **Patch index**: `k = 14` in `studies/exploration-registry.json`.
- **Data source**: Local ZTF DR24 HATS light-curve Parquet, partition `[5, 0, 7832]`; its published MD5 will be checked before analysis.
- **Sky cone**: center `(RA, Dec) = (239.000°, -2.300°)`, radius `0.25°`. The center maps to NESTED HEALPix pixel 7832. `ExplorationRegistry.check_overlap` found no overlap with the 13 recorded patches at this radius.
- **Selection**: ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search**: Frozen version 2 method, `periods2.best_periods`; the code and thresholds are fixed in `reproduce.py` before reading this patch's light curves.
- **Decision threshold**: For every eligible star in this patch, retain only `log10(FAP) < -5 - log10(14 × 15) - log10(max(n_14, 1))`, the sequential alpha-spending rule for patch 14. `n_14` is counted from the locked selection above. No older per-patch or cumulative threshold will decide survival.
- **Checks, in order**: reject schedule/lunar aliases, brighter ZTF neighbours within 5 arcseconds, and any candidate that fails the same-period check in matched `g`-band data; then query unrestricted live VSX, SIMBAD, targeted variability catalogues, the 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2. If the all-catalogue inventory does not complete, record novelty as `insufficiently_checked`.
- **Independent validation**: No ATLAS forced-photometry request is included in this plan. A candidate remains unresolved without independent data; any later request needs its own pre-data plan and the applicable approval.
- **Budget**: 30 minutes from authorization; stop when reached, leave the last completed checkpoint intact, and state the next step.
- **Seen before this plan**: Results and reports for patches p001–p013, including the earlier candidates and schedule aliases; the registry totals 10,859 searched stars. These are exploratory results, not a confirmatory test.

This plan was committed before reading the light curves from the selected cone.
