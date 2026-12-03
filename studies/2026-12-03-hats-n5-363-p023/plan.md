# Exploratory Discovery Plan: Patch `hats-n5-363-p023`

- **Date**: `2026-12-03`
- **Mode**: Exploratory Discovery (`exploratory: true`); next sequential patch after p022.
- **Patch index**: `k = 23` in `studies/exploration-registry.json`.
- **Data source**: Local ZTF DR24 HATS light-curve partition `[5, 0, 363]`, already fetched and MD5-verified for p018.
- **Sky cone**: center `(RA, Dec) = (71.000°, +44.000°)`, radius `0.08°`. A 72-point perimeter check remains in NESTED HEALPix Npix 363, and the committed registry's `ExplorationRegistry.check_overlap` reports no overlap with earlier patches.
- **Selection**: ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search**: Frozen version 2 method, `periods2.best_periods`; its frequency grid masks daily and lunar aliases. The reproduction code is committed with this plan before reading light curves from this cone.
- **Decision threshold**: For each eligible star, retain only `log10(FAP) < -5 - log10(23 × 24) - log10(max(n_23, 1))`, the sequential alpha-spending rule for patch 23. `n_23` is counted from the selection above. No older per-patch or cumulative threshold decides survival.
- **Checks, in order**: reject `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query unrestricted live VSX, SIMBAD, targeted variability catalogues, the 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 mean-catalogue data. If the VizieR all-catalogue inventory does not complete, record novelty as `insufficiently_checked`.
- **Independent validation**: No ATLAS forced-photometry request is included in this plan. A survivor remains unresolved without independent-survey data; any later request requires its own pre-data plan and applicable authorization.
- **External actions**: No catalogue submissions or accounts.

This plan and reproduction script are fixed before analyzing light curves from this cone.
