# Exploratory Discovery Plan: Patch `hats-n5-7605-p098`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory discovery; next sequential patch after p097.
- **Patch index:** `k = 98` in `studies/exploration-registry.json` (97 recorded patches at planning time).
- **Data source:** local ZTF DR24 HATS light-curve partition `[5, 0, 7605]` in the configured HATS store.
- **Sky cone:** center `(RA, Dec) = (285.600°, +4.600°)`, radius `0.08°`. The center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 7605]`; the registry reports no overlap with prior cones.
- **Selection:** ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search:** frozen `periods2` version 2 implementation, masking daily and lunar alias frequencies.
- **Decision threshold:** retain only `log10(FAP) < -5 - log10(98 × 99) - log10(max(n_98, 1))`, the sequential alpha-spending rule. The script computes its numeric value from the eligible-star count before evaluating survivors.
- **Checks, in order:** reject schedule aliases, brighter ZTF neighbours within 5 arcseconds, and candidates without a matched clean g-band period within 1% of the same period or its half/double. Remaining objects receive live VSX, SIMBAD, targeted and unrestricted 5-arcsecond VizieR, Gaia DR3, and Pan-STARRS1 DR2 checks. An incomplete inventory leaves novelty `insufficiently_checked`.
- **Independent validation:** no ATLAS request in this patch. Candidates remain unresolved without independent-survey evidence.
- **External actions:** no catalogue submissions or account creation.

The plan and reproduction script are committed before reading light curves in the cone.
