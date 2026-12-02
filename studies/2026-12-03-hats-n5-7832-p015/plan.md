# Exploratory Discovery Plan: Patch `hats-n5-7832-p015`

- **Date**: `2026-12-03`
- **Mode**: Exploratory Discovery (`exploratory: true`); this patch follows the completed p014 checkpoint.
- **Patch index**: `k = 15` in `studies/exploration-registry.json`.
- **Data source**: Local ZTF DR24 HATS light-curve Parquet, partition `[5, 0, 7832]`; verify the published MD5 before analysis.
- **Sky cone**: center `(RA, Dec) = (238.500°, -1.900°)`, radius `0.25°`. The center maps to NESTED HEALPix pixel 7832. The registry geometry check found no overlap with the 14 completed patches.
- **Selection**: ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search**: Frozen version 2 method, `periods2.best_periods`; its frequency grid masks daily and lunar aliases. The code and threshold rule are fixed in `reproduce.py` before reading this patch's light curves.
- **Decision threshold**: For each eligible star, retain only `log10(FAP) < -5 - log10(15 × 16) - log10(max(n_15, 1))`, the sequential alpha-spending rule for patch 15. `n_15` is counted from the locked selection above. No older per-patch or cumulative threshold decides survival.
- **Checks, in order**: reject the `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query unrestricted live VSX, SIMBAD, targeted variability catalogues, the 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 epoch photometry. If the VizieR all-catalogue inventory does not complete, record novelty as `insufficiently_checked`.
- **Independent validation**: No ATLAS forced-photometry request is included in this plan. A survivor remains unresolved without independent-survey data; any later request needs its own pre-data plan and the applicable approval.
- **External actions**: No catalogue submissions or accounts.
- **Prior context**: The registry records 14 completed, non-overlapping patches and 11,026 searched stars. The previous 30-minute authorization was for the preceding work session; this plan makes no claim that any particular candidate will be found.

This plan and its reproduction script are committed before reading light curves from the selected cone.
