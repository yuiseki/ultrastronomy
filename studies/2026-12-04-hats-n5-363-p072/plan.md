# Exploratory Discovery Plan: Patch `hats-n5-363-p072`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory discovery; next sequential patch after p071.
- **Patch index:** `k = 72` in `studies/exploration-registry.json` (71 completed patches, 31,953 searched stars at planning time).
- **Data source:** local ZTF DR24 HATS light-curve partition `[5, 0, 363]`; the partition is present in the configured local HATS store.
- **Sky cone:** center `(RA, Dec) = (70.000°, +43.550°)`, radius `0.06°`. The center and 144 sampled perimeter positions map to NESTED HEALPix `[5, 0, 363]`. `ExplorationRegistry.check_overlap` reports no overlap with prior patches.
- **Selection:** ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search:** frozen `periods2` version 2 implementation, masking daily and lunar alias frequencies, unchanged from preceding patches.
- **Decision threshold:** retain only `log10(FAP) < -5 - log10(72 × 73) - log10(max(n_72, 1))`, the sequential alpha-spending rule. The code computes the numeric threshold once the eligible-star count is known. No older threshold decides survival.
- **Checks, in order:** reject `near_alias_2pct` schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched `catflags == 0` g-band period within 1% of the same period or its half/double. For remaining objects query live VSX, SIMBAD, targeted variability catalogues, unrestricted 5-arcsecond VizieR all-catalogue inventory, Gaia DR3 and Pan-STARRS1 DR2 mean-catalogue data. An incomplete VizieR inventory leaves novelty `insufficiently_checked`.
- **Independent validation:** no ATLAS request in this patch plan. Any candidate remains unresolved without independent-survey evidence. An ATLAS request requires a separate plan committed before reading that data and the workflow's novelty conditions.
- **External actions:** no catalogue submissions or account creation.

This plan and its reproduction script are committed before reading light curves from the cone.
