# Exploratory Discovery Plan: Patch `hats-n5-10943-p104`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory discovery; sequential patch after p103.
- **Patch index:** `k = 104` in `studies/exploration-registry.json` (103 recorded patches at planning time).
- **Data source:** locally present ZTF DR24 HATS light-curve partition `[5, 10000, 10943]`.
- **Sky cone:** center `(RA, Dec) = (191.500°, -31.500°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `[5, 10000, 10943]`; no registry overlap was found.
- **Selection:** clean ZTF `r` band (`filterid = 2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` version 2 with daily and lunar alias masking. The survival threshold is the sequential rule at patch index 104 and the eligible-star count.
- **Checks:** local schedule aliases, brighter ZTF neighbours within 5 arcseconds and matched clean g-band periodicity precede live VSX, SIMBAD, targeted and unrestricted VizieR, Gaia DR3 and Pan-STARRS1 DR2 checks. Incomplete catalogue inventories remain `insufficiently_checked`.
- **Independent validation:** no ATLAS request in this patch; surviving candidates remain unresolved without independent-survey evidence.
- **External actions:** no catalogue submissions or account creation.

The plan and reproduction script are committed before reading light curves in this cone.
