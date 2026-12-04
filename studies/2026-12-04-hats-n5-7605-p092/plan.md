# Exploratory Discovery Plan: Patch `hats-n5-7605-p092`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory discovery; next sequential patch after p091.
- **Patch index:** `k = 92` in `studies/exploration-registry.json` (91 recorded patches at planning time).
- **Data source:** local ZTF DR24 HATS light-curve partition `[5, 0, 7605]` in the configured HATS store.
- **Sky cone:** center `(RA, Dec) = (285.200°, +4.000°)`, radius `0.08°`. The center and 72 sampled perimeter positions map to NESTED HEALPix `[5, 0, 7605]`; `ExplorationRegistry.check_overlap` reports no overlap with earlier patches. A pre-data geometry check rejected an earlier proposed center at `(285.000°, +4.000°)` because its perimeter crossed into tile 7604; this plan uses the verified center instead.
- **Selection:** ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search:** frozen `periods2` version 2 implementation, masking daily and lunar alias frequencies.
- **Decision threshold:** retain only `log10(FAP) < -5 - log10(92 × 93) - log10(max(n_92, 1))`, the sequential alpha-spending rule. The script computes the numeric value from the eligible-star count before evaluating survivors.
- **Checks, in order:** reject `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query live VSX, SIMBAD, targeted variability catalogues, unrestricted 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 mean-catalogue data. An incomplete VizieR inventory leaves novelty `insufficiently_checked`.
- **Independent validation:** no ATLAS request in this patch plan. Any candidate remains unresolved without independent-survey evidence. ATLAS requires a separate validation plan committed before reading that data and the workflow's novelty conditions.
- **External actions:** no catalogue submissions or account creation.

This plan and its reproduction script are committed before reading light curves from the cone.
