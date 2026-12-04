# Exploratory Discovery Plan: Patch `hats-n5-7831-p111`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory discovery; sequential patch after p110.
- **Patch index:** `k = 111` in `studies/exploration-registry.json` (110 recorded patches at planning time).
- **Data source:** locally present ZTF DR24 HATS light-curve partition `[5, 0, 7831]`.
- **Sky cone:** center `(RA, Dec) = (244.700°, +0.800°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 7831]`; registry overlap check is clear.
- **Selection:** clean ZTF `r` band (`filterid = 2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` version 2 with daily and lunar alias masking. Survival threshold is the sequential rule for k=111 and the eligible-star count: `log10 FAP < -5 - log10(111 × 112) - log10(max(n_111, 1))`.
- **Checks:** schedule aliases, brighter ZTF neighbours within 5 arcseconds and matched clean g-band periodicity precede live VSX, SIMBAD, targeted and unrestricted VizieR, Gaia DR3 and Pan-STARRS1 DR2 checks. Incomplete all-catalogue inventory remains `insufficiently_checked`.
- **Independent validation:** no ATLAS request in this patch; surviving candidates remain unresolved without independent-survey evidence.
- **External actions:** no catalogue submissions or account creation.

This plan and reproduction script are committed before reading light curves in this cone.
