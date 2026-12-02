# Exploratory Discovery Plan: Patch `hats-n5-7832-p017`

- **Date**: `2026-12-03`
- **Mode**: Exploratory Discovery (`exploratory: true`); next patch after p016, whose plan and run are in progress.
- **Patch index**: `k = 17` in the sequential exploration, following the 16th patch p016.
- **Data source**: Local ZTF DR24 HATS light-curve Parquet, partition `[5, 0, 7832]`; verify its published MD5 before analysis.
- **Sky cone**: center `(RA, Dec) = (239.500°, -2.000°)`, radius `0.25°`. The center maps to NESTED HEALPix pixel 7832. The registry geometry check found no overlap with completed patches; the cone is also 5.713° from p016's planned centre.
- **Selection**: ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search**: Frozen version 2 method, `periods2.best_periods`; its frequency grid masks daily and lunar aliases. The code and threshold rule are fixed in `reproduce.py` before reading this patch's light curves.
- **Decision threshold**: For each eligible star, retain only `log10(FAP) < -5 - log10(17 × 18) - log10(max(n_17, 1))`, the sequential alpha-spending rule for patch 17. `n_17` is counted from the locked selection above. No older per-patch or cumulative threshold decides survival.
- **Checks, in order**: reject the `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query unrestricted live VSX, SIMBAD, targeted variability catalogues, the 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 epoch photometry. If the VizieR all-catalogue inventory does not complete, record novelty as `insufficiently_checked`.
- **Independent validation**: No ATLAS forced-photometry request is included in this plan. A survivor remains unresolved without independent-survey data; any later request needs its own pre-data plan and the applicable approval.
- **External actions**: No catalogue submissions or accounts.

This plan and its reproduction script are committed before reading light curves from the selected cone.
