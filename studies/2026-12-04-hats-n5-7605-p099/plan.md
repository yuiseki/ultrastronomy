# Exploratory Discovery Plan: Patch `hats-n5-7605-p099`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory discovery; next sequential patch after p098.
- **Patch index:** `k = 99` in `studies/exploration-registry.json` (98 recorded patches at planning time).
- **Data source:** local ZTF DR24 HATS light-curve partition `[5, 0, 7605]`.
- **Sky cone:** center `(RA, Dec) = (285.400°, +4.800°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 7605]`; overlap check against the registry returned none.
- **Selection:** ZTF `r` band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude `15.5 <= r_med <= 18.2`.
- **Search:** frozen `periods2` version 2 implementation, masking daily and lunar alias frequencies.
- **Decision threshold:** retain only `log10(FAP) < -5 - log10(99 × 100) - log10(max(n_99, 1))`, the sequential alpha-spending rule computed from the eligible-star count.
- **Checks, in order:** schedule aliases, brighter ZTF neighbours within 5 arcseconds, and matched clean g-band periodicity within 1% of the same period or its half/double. Remaining objects receive live VSX, SIMBAD, targeted and unrestricted 5-arcsecond VizieR, Gaia DR3, and Pan-STARRS1 DR2 checks. An incomplete all-catalogue inventory leaves novelty `insufficiently_checked`.
- **Independent validation:** this patch does not query ATLAS. Candidates remain unresolved without independent-survey evidence.
- **External actions:** no catalogue submissions or account creation.

The plan and reproduction script are committed before reading light curves in this cone.
