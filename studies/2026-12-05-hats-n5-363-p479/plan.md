# Exploratory Discovery Plan: Patch `hats-n5-363-p479`

- **Date:** 2026-12-05.
- **Mode:** exploratory continuation; p478 is the last completed patch.
- **Patch index:** `k = 479` in `studies/exploration-registry.json` (478 recorded patches before planning).
- **Reason for radius:** the standard 0.08° selector found no non-overlapping cone in its bounded search over currently available local partitions. Continue with a 0.04° cone; period search, cuts, and triage remain unchanged. Its quarter-area cone is not directly comparable with standard-radius patches and is not a yield estimate.
- **Selection:** use only local HATS partition inventory metadata and registry geometry. Rank partitions by the existing patches-per-byte rule and run the seeded sampler (seed 479) with radius set to 0.04°. It selected `(RA, Dec) = (71.496974°, +43.118458°)` in Norder=5, Dir=0, Npix=363. The center and 72 perimeter samples map to that partition; the registry overlap check is clear. No light-curve values or candidate outcomes informed selection.
- **Data source:** reuse local ZTF DR24 HATS partition `lc/dataset/Norder=5/Dir=0/Npix=363/part0.snappy.parquet`; no download.
- **Selection cuts:** ZTF r band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** unchanged `periods2` v2 with existing daily/lunar masking. For eligible count `n`, apply `log10 FAP < -5 - log10(479 × 480) - log10(max(n,1))`.
- **Triage and novelty:** run existing alias, brighter-neighbour, clean g-band, VSX, SIMBAD, VizieR, Gaia DR3 and Pan-STARRS1 checks. Incomplete all-catalogue searches remain `insufficiently_checked`; they do not qualify for ATLAS requests or novelty claims.
- **Scope:** finite-cache, geometry-conditioned exploratory work. Do not generalize yield to the sky or variable-star population. No algorithm change or external data download is planned.

This plan and its reproduction script are committed before reading light curves in this cone.
