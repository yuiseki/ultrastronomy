# Exploratory Discovery Plan: Patch `hats-n5-7832-p106`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory discovery; sequential patch after p105.
- **Patch index:** `k = 106` in `studies/exploration-registry.json` (105 recorded patches at planning time).
- **Data source:** locally present ZTF DR24 HATS light-curve partition `[5, 0, 7832]`.
- **Sky cone:** center `(RA, Dec) = (239.500°, -0.500°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 7832]`; the registry reports no overlap with earlier patches.
- **Selection:** clean ZTF `r` band (`filterid = 2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` version 2 with daily and lunar alias masking; survival uses the sequential alpha-spending threshold at patch index 106 and the eligible-star count.
- **Checks:** schedule aliases, brighter ZTF neighbours within 5 arcseconds and matched clean g-band periodicity precede live VSX, SIMBAD, targeted and unrestricted VizieR, Gaia DR3 and Pan-STARRS1 DR2 checks. Incomplete all-catalogue inventory remains `insufficiently_checked`.
- **Independent validation:** no ATLAS request in this patch; surviving candidates remain unresolved without independent-survey evidence.
- **External actions:** no catalogue submissions or account creation.

The plan and reproduction script are committed before reading light curves in this cone.
