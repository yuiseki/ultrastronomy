# Exploratory Discovery Plan: Patch `hats-n5-363-p021`

- **Date**: `2026-12-03`
- **Mode**: Exploratory Discovery (`exploratory: true`); next sequential patch after p020.
- **Patch index**: `k = 21` in `studies/exploration-registry.json`.
- **Data source**: Local ZTF DR24 HATS light-curve partition `[5, 0, 363]`, already fetched and MD5-verified for p018 (`81c541a516695cc91ff1504ea0b2ee95`). This patch uses a different sky cone in that partition.
- **Sky cone**: center `(RA, Dec) = (70.800°, +42.600°)`, radius `0.10°`. The center maps to NESTED HEALPix pixel 363. A 72-point perimeter check remains within the partition; `ExplorationRegistry.check_overlap` reports no overlap with any recorded patch.
- **Selection**: ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search**: Frozen version 2 method, `periods2.best_periods`; its frequency grid masks daily and lunar aliases. The reproduction code and threshold rule are fixed in this plan's commit before reading light curves from this cone.
- **Decision threshold**: For each eligible star, retain only `log10(FAP) < -5 - log10(21 × 22) - log10(max(n_21, 1))`, the sequential alpha-spending rule for patch 21. `n_21` is counted from the selection above. No older per-patch or cumulative threshold decides survival.
- **Checks, in order**: reject `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query unrestricted live VSX, SIMBAD, targeted variability catalogues, the 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 epoch photometry. If the VizieR all-catalogue inventory does not complete, record novelty as `insufficiently_checked`.
- **Independent validation**: No ATLAS forced-photometry request is included in this plan. A survivor remains unresolved without independent-survey data; any later request requires its own pre-data plan and applicable authorization.
- **External actions**: No catalogue submissions or accounts.

This plan and reproduction script are committed before analyzing light curves from this cone.
