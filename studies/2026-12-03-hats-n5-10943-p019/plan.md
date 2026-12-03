# Exploratory Discovery Plan: Patch `hats-n5-10943-p019`

- **Date**: `2026-12-03`
- **Mode**: Exploratory Discovery (`exploratory: true`); next sequential patch after p018.
- **Patch index**: `k = 19` in `studies/exploration-registry.json`.
- **Data source**: Official public ZTF DR24 HATS light-curve partition `[5, 10000, 10943]`, listed in the published partition index with 6,561 rows. The partition is not yet in the local store. Fetch only after committing this plan and verify its published MD5 before analysis.
- **Sky cone**: center `(RA, Dec) = (191.200°, -32.400°)`, radius `0.20°`. The center maps to NESTED HEALPix pixel 10943. A 72-point perimeter check remains inside the partition; `ExplorationRegistry.check_overlap` reports no overlap with recorded patches.
- **Selection**: ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search**: Frozen version 2 method, `periods2.best_periods`; its frequency grid masks daily and lunar aliases. The reproduction code and threshold rule are fixed in this plan's commit before reading light curves from the cone.
- **Decision threshold**: For each eligible star, retain only `log10(FAP) < -5 - log10(19 × 20) - log10(max(n_19, 1))`, the sequential alpha-spending rule for patch 19. `n_19` is counted from the selection above. No older per-patch or cumulative threshold decides survival.
- **Checks, in order**: reject `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query unrestricted live VSX, SIMBAD, targeted variability catalogues, the 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 epoch photometry. If the VizieR all-catalogue inventory does not complete, record novelty as `insufficiently_checked`.
- **Independent validation**: No ATLAS forced-photometry request is included in this plan. A survivor remains unresolved without independent-survey data; any later request requires its own pre-data plan and applicable authorization.
- **External actions**: No catalogue submissions or accounts.

This plan and reproduction script are committed before downloading or reading the selected light curves.
