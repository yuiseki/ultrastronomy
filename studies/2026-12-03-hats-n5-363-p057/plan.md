# Exploratory Discovery Plan: Patch `hats-n5-363-p057`

- **Date**: `2026-12-03`
- **Mode**: Exploratory Discovery (`exploratory: true`); next sequential patch after p056.
- **Patch index**: `k = 57` in `studies/exploration-registry.json`.
- **Data source**: Local MD5-verified ZTF DR24 HATS light-curve partition `[5, 0, 363]`, already fetched.
- **Sky cone**: center `(RA, Dec) = (70.060°, +42.800°)`, radius `0.08°`. The center and 72 perimeter points map to NESTED HEALPix `[5,0,363]` using repository `ang2pix_nest`; `ExplorationRegistry.check_overlap` reports no overlap with any earlier patch.
- **Selection**: ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search**: Frozen version 2 method, `periods2.best_periods`; frequency grid masks daily and lunar aliases. Reproduction code is committed with this plan before reading light curves from this cone.
- **Decision threshold**: For each eligible star, retain only `log10(FAP) < -5 - log10(57 × 58) - log10(max(n_57, 1))`, the sequential alpha-spending rule for patch 57. No older per-patch or cumulative threshold decides survival.
- **Checks, in order**: reject `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query unrestricted live VSX, SIMBAD, targeted variability catalogues, the 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 mean-catalogue data. If the VizieR all-catalogue inventory does not complete, record novelty as `insufficiently_checked`.
- **Independent validation**: No ATLAS forced-photometry request is included in this plan. A survivor remains unresolved without independent-survey data; any later request requires its own pre-data plan and applicable authorization.
- **External actions**: No catalogue submissions or accounts.

This plan and reproduction script are fixed before analyzing light curves from this cone.
