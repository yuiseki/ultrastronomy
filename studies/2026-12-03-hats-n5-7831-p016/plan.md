# Exploratory Discovery Plan: Patch `hats-n5-7831-p016`

- **Date**: `2026-12-03`
- **Mode**: Exploratory Discovery (`exploratory: true`); continue the registry from completed patch p015.
- **Patch index**: `k = 16` in `studies/exploration-registry.json`.
- **Data source**: Local ZTF DR24 HATS light-curve Parquet, partition `[5, 0, 7831]`; verify its published MD5 before analysis.
- **Sky cone**: center `(RA, Dec) = (244.300°, +1.100°)`, radius `0.20°`. The center maps to NESTED HEALPix pixel 7831. The registry geometry check found no overlap with the 15 completed patches.
- **Selection**: ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search**: Frozen version 2 method, `periods2.best_periods`; its frequency grid masks daily and lunar aliases. The code and threshold rule are fixed in `reproduce.py` before reading this patch's light curves.
- **Decision threshold**: For each eligible star, retain only `log10(FAP) < -5 - log10(16 × 17) - log10(max(n_16, 1))`, the sequential alpha-spending rule for patch 16. `n_16` is counted from the locked selection above. No older per-patch or cumulative threshold decides survival.
- **Checks, in order**: reject the `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query unrestricted live VSX, SIMBAD, targeted variability catalogues, the 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 epoch photometry. If the VizieR all-catalogue inventory does not complete, record novelty as `insufficiently_checked`.
- **Independent validation**: No ATLAS forced-photometry request is included in this plan. A survivor remains unresolved without independent-survey data; any later request needs its own pre-data plan and the applicable approval.
- **External actions**: No catalogue submissions or accounts.

This plan and its reproduction script are committed before reading light curves from the selected cone.
