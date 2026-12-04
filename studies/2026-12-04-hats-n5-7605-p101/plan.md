# Exploratory Discovery Plan: Patch `hats-n5-7605-p101`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory discovery; sequential patch after p100.
- **Patch index:** `k = 101` in `studies/exploration-registry.json` (100 recorded patches at planning time).
- **Data source:** local ZTF DR24 HATS light-curve partition `[5, 0, 7605]`.
- **Sky cone:** center `(RA, Dec) = (286.200°, +5.000°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 7605]`; registry overlap check returned none.
- **Selection:** ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude `15.5 <= r_med <= 18.2`.
- **Search:** frozen `periods2` version 2 with daily and lunar alias masking. The threshold uses sequential alpha spending at patch index 101 and the selected-star count.
- **Checks:** local schedule alias, brighter-neighbour, and matched clean g-band checks precede live VSX, SIMBAD, targeted and unrestricted VizieR, Gaia DR3 and Pan-STARRS1 DR2 checks. Incomplete inventory remains `insufficiently_checked`.
- **Independent validation:** no ATLAS request in this patch. Candidates remain unresolved without independent-survey evidence.
- **External actions:** no catalogue submissions or account creation.

The plan and reproduction script are committed before querying light curves in this cone.
