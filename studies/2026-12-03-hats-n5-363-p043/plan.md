# Exploratory Discovery Plan: Patch `hats-n5-363-p043`

- **Date**: `2026-12-03`
- **Mode**: Exploratory Discovery (`exploratory: true`); next sequential patch after p042.
- **Patch index**: `k = 43` in `studies/exploration-registry.json`.
- **Data source**: Local ZTF DR24 HATS light-curve partition `[5, 0, 363]`, already fetched and MD5-verified.
- **Sky cone**: center `(RA, Dec) = (70.000°, +43.000°)`, radius `0.08°`. Center and 72 perimeter points map to NESTED HEALPix Npix 363; `ExplorationRegistry.check_overlap` reports no overlap with earlier patches.
- **Selection**: ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search**: Frozen version 2 method, `periods2.best_periods`; frequency grid masks daily and lunar aliases. Reproduction code is committed with this plan before reading light curves from this cone.
- **Decision threshold**: For each eligible star, retain only `log10(FAP) < -5 - log10(43 × 44) - log10(max(n_43, 1))`, the sequential alpha-spending rule for patch 43. No older per-patch threshold decides survival.
- **Checks, in order**: reject `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query unrestricted live VSX, SIMBAD, targeted variability catalogues, the 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 mean-catalogue data. If the VizieR all-catalogue inventory does not complete, record novelty as `insufficiently_checked`.
- **Independent validation**: No ATLAS forced-photometry request is included in this plan. A survivor remains unresolved without independent-survey data; any later request requires its own pre-data plan and applicable authorization.
- **External actions**: No catalogue submissions or accounts.

This plan and reproduction script are fixed before analyzing light curves from this cone.
