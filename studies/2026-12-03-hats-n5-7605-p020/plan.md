# Exploratory Discovery Plan: Patch `hats-n5-7605-p020`

- **Date**: `2026-12-03`
- **Mode**: Exploratory Discovery (`exploratory: true`); next sequential patch after p019.
- **Patch index**: `k = 20` in `studies/exploration-registry.json`.
- **Data source**: Official public ZTF DR24 HATS light-curve partition `[5, 0, 7605]`, listed in the published partition index with 899,870 rows. It is not yet in the local store. Fetch only after committing this plan and verify its published MD5 before analysis.
- **Sky cone**: center `(RA, Dec) = (285.500°, +3.900°)`, radius `0.20°`. The center maps to NESTED HEALPix pixel 7605. A 72-point perimeter check remains within the partition; `ExplorationRegistry.check_overlap` reports no overlap with recorded patches.
- **Selection**: ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search**: Frozen version 2 method, `periods2.best_periods`; its frequency grid masks daily and lunar aliases. The reproduction code and threshold rule are fixed in this plan's commit before reading light curves from the cone.
- **Decision threshold**: For each eligible star, retain only `log10(FAP) < -5 - log10(20 × 21) - log10(max(n_20, 1))`, the sequential alpha-spending rule for patch 20. `n_20` is counted from the selection above. No older per-patch or cumulative threshold decides survival.
- **Checks, in order**: reject `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query unrestricted live VSX, SIMBAD, targeted variability catalogues, the 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 epoch photometry. If the VizieR all-catalogue inventory does not complete, record novelty as `insufficiently_checked`.
- **Independent validation**: No ATLAS forced-photometry request is included in this plan. A survivor remains unresolved without independent-survey data; any later request requires its own pre-data plan and applicable authorization.
- **External actions**: No catalogue submissions or accounts.

This plan and reproduction script are committed before downloading or reading the selected light curves.
