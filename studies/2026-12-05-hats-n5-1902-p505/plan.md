# Exploratory Discovery Plan: Patch `hats-n5-1902-p505`

- **Date:** `2026-12-05`.
- **Mode:** Exploratory discovery; sequential patch after p504.
- **Patch index:** `k = 505` in `studies/exploration-registry.json` (504 recorded patches at planning time).
- **Data source:** locally present ZTF DR24 HATS light-curve partition `[5, 0, 1902]`.
- **Sky cone:** center `(RA, Dec) = (142.000000°, +69.500000°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 1902]`; registry overlap check is clear.
- **Selection:** clean ZTF `r` band (`filterid = 2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` version 2 with daily and lunar alias masking. Survival threshold is the sequential rule for k=505 and eligible count n: `log10 FAP < -5 - log10(505 × 506) - log10(max(n, 1))`.
- **Checks:** schedule aliases, brighter ZTF neighbours within 5 arcseconds and matched clean g-band periodicity precede live VSX, SIMBAD, targeted and unrestricted VizieR, Gaia DR3 and Pan-STARRS1 DR2 checks. Incomplete all-catalogue inventory remains `insufficiently_checked`.
- **Independent validation:** no ATLAS request in this patch; surviving candidates remain unresolved without independent-survey evidence.
- **External actions:** no catalogue submissions or account creation.

## Adaptive selection context

This cone was selected after reviewing recent registry counts to avoid spending another run in the low-yield Npix 4341: p501 searched 3 and p504 searched 1 eligible curves there, while p502 and p503 searched 23 and 15 in Npix 1902. The center (142°, +69.5°) is a new, non-overlapping location in Npix 1902; it is not selected using prior candidate identities or flag outcomes. This is an adaptive efficiency pilot, not a random sky sample. Its yield cannot be generalized to the full sky or to the variable-star population.

This plan and reproduction script are committed before reading light curves in this cone.
