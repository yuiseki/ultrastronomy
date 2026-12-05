# Exploratory Discovery Plan: Patch `hats-n5-363-p483`

- **Date:** 2026-12-05.
- **Mode:** exploratory continuation; p482 is the last completed patch.
- **Patch index:** `k = 483` in `studies/exploration-registry.json` (482 recorded patches before planning).
- **Reason for radius:** p477 documented failure of the bounded standard-radius selector. Continue the existing metadata-only exploration with a 0.04° cone; search code, cuts and triage remain frozen. Its quarter-area is not directly comparable with standard-radius patches and is not a yield estimate.
- **Selection:** only the local HATS partition inventory metadata and registry geometry were used. The existing partition-size/patch-count ranking and seeded sampler (seed 483, radius 0.04°) selected `(RA, Dec) = (71.458095°, +44.511896°)` in Norder=5, Dir=0, Npix=363. The center and 72 perimeter samples map to that partition and the registry overlap check is clear. No light-curve values or candidate outcomes informed selection.
- **Data source:** reuse local ZTF DR24 HATS partition `lc/dataset/Norder=5/Dir=0/Npix=363/part0.snappy.parquet`; no download.
- **Selection cuts:** ZTF r band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** unchanged `periods2` v2 with existing daily/lunar masking. For eligible count `n`, apply the sequential threshold `log10 FAP < -5 - log10(483 × 484) - log10(max(n,1))`.
- **Triage and novelty:** run existing alias, brighter-neighbour, clean g-band, VSX, SIMBAD, VizieR, Gaia DR3 and Pan-STARRS1 checks. Incomplete all-catalogue searches remain `insufficiently_checked`; they do not qualify for ATLAS requests or novelty claims.
- **Scope:** finite-cache, geometry-conditioned exploratory work. Do not generalize yield to the sky or variable-star population. No algorithm change or external data download is planned.

This frozen plan and its reproduction script are committed before reading light curves in this cone.
