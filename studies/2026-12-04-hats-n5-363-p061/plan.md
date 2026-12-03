# Exploratory Discovery Plan: Patch `hats-n5-363-p061`

- **Date:** `2026-12-04`
- **Mode:** Exploratory discovery; next sequential patch after p060.
- **Patch index:** `k = 61` in `studies/exploration-registry.json` (60 patches, 27,761 searched stars at planning time).
- **Data source:** local ZTF DR24 HATS light-curve partition `[5, 0, 363]`; the parquet already exists at the configured HATS store. The run uses the local dataset and the established MD5-verified HATS store.
- **Sky cone:** center `(RA, Dec) = (70.200°, +42.400°)`, radius `0.08°`. The center and 144 sampled perimeter positions map to NESTED HEALPix `[5, 0, 363]`. The exploration registry reports no overlap with prior patches.
- **Selection:** ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search:** frozen `periods2` version 2 implementation, masking daily and lunar alias frequencies, unchanged from the preceding patches.
- **Decision threshold:** for each eligible star, retain only `log10(FAP) < -5 - log10(61 × 62) - log10(max(n_61, 1))`, the sequential alpha-spending rule. The code computes the numeric threshold after the eligible-star count is known. No older threshold decides survival.
- **Checks, in order:** reject `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query live VSX, SIMBAD, targeted variability catalogues, an unrestricted 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 mean-catalogue data. If the all-catalogue VizieR inventory does not complete, novelty is `insufficiently_checked`.
- **Independent validation:** no ATLAS request in this patch plan. A candidate remains unresolved without independent-survey data. Any ATLAS request requires a separate validation plan committed before reading that data and must satisfy the workflow's novelty conditions.
- **External actions:** no catalogue submissions or accounts.

This plan and its reproduction script are committed before reading light curves from the cone.
