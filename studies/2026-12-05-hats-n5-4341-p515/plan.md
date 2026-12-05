# Exploratory Discovery Plan: Patch `hats-n5-4341-p515`

- **Date:** `2026-12-05`.
- **Mode:** Exploratory discovery; sequential patch after p514.
- **Patch index:** `k = 515` in `studies/exploration-registry.json` (514 recorded patches at planning time).
- **Data source:** locally present ZTF DR24 HATS light-curve partition `[5, 0, 4341]`.
- **Sky cone:** center `(RA, Dec) = (4.341915°, -4.469103°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 4341]`; registry overlap check is clear.
- **Selection:** clean ZTF `r` band (`filterid = 2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` version 2 with daily and lunar alias masking. Survival threshold is the sequential rule for k=515 and eligible count n: `log10 FAP < -5 - log10(515 × 516) - log10(max(n, 1))`.
- **Checks:** schedule aliases, brighter ZTF neighbours within 5 arcseconds and matched clean g-band periodicity precede live VSX, SIMBAD, targeted and unrestricted VizieR, Gaia DR3 and Pan-STARRS1 DR2 checks. Incomplete all-catalogue inventory remains `insufficiently_checked`.
- **Independent validation:** no ATLAS request in this patch; surviving candidates remain unresolved without independent-survey evidence.
- **External actions:** no catalogue submissions or account creation.

This plan and reproduction script are committed before reading light curves in this cone.
