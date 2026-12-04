# Exploratory Discovery Plan: Patch `hats-n5-7605-p100`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory discovery; sequential patch after p099.
- **Patch index:** `k = 100` in `studies/exploration-registry.json` (99 recorded patches at planning time).
- **Data source:** local ZTF DR24 HATS light-curve partition `[5, 0, 7605]`.
- **Sky cone:** center `(RA, Dec) = (285.400°, +5.000°)`, radius `0.08°`. The center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 7605]`; the registry reports no overlap.
- **Selection:** ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude `15.5 <= r_med <= 18.2`.
- **Search:** frozen `periods2` version 2, masking daily and lunar aliases.
- **Decision threshold:** sequential alpha spending for patch 100, computed from the eligible-star count before survivor selection.
- **Checks:** local schedule aliases, brighter ZTF neighbours within 5 arcseconds, matched clean g-band periodicity; only candidates passing local triage receive live VSX, SIMBAD, targeted and unrestricted 5-arcsecond VizieR, Gaia DR3 and Pan-STARRS1 DR2 checks. Incomplete inventories remain `insufficiently_checked`.
- **Independent validation:** no ATLAS request in this patch; unresolved objects require separate independent-survey evidence.
- **External actions:** no catalogue submissions or account creation.

The plan and reproduction script are committed before reading light curves in this cone.
