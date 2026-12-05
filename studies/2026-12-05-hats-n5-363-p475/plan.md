# Exploratory Discovery Plan: Patch `hats-n5-363-p475`

- **Date:** 2026-12-05.
- **Mode:** exploratory continuation; p474 is the last completed patch.
- **Patch index:** `k = 475` in `studies/exploration-registry.json` (474 completed patches before planning).
- **Reason for radius:** the standard 0.08° geometry selector failed to locate a non-overlapping cone after its bounded search across the existing local partitions. A smaller 0.04° cone is used to test the remaining geometric gaps; the frozen period search and candidate cuts are unchanged. Its smaller area means fewer expected sources and this patch is not treated as a yield estimate.
- **Selection:** use the existing local HATS partition inventory and registry geometry only. Rank partitions by the existing patches-per-byte rule and use the existing seeded center sampler with seed 475, configured for a 0.04° radius. The selected center was `(RA, Dec) = (71.664858°, +43.717163°)` in Norder=5, Dir=0, Npix=363. Center and 72 perimeter points map to that partition; `ExplorationRegistry.check_overlap` reports no overlap. No light-curve values, candidates, or outcomes were used in selection.
- **Data source:** reuse the already-present ZTF DR24 HATS partition `lc/dataset/Norder=5/Dir=0/Npix=363/part0.snappy.parquet`; no download.
- **Selection cuts:** ZTF r band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** unchanged `periods2` v2, with its existing daily/lunar masking. For eligible count `n`, use the sequential survival threshold `log10 FAP < -5 - log10(475 × 476) - log10(max(n,1))`.
- **Triage and novelty:** run the existing local alias, brighter-neighbour, clean g-band, VSX, SIMBAD, VizieR, Gaia DR3 and Pan-STARRS1 checks. Incomplete all-catalogue searches remain `insufficiently_checked`; they do not qualify for ATLAS requests or novelty claims.
- **Scope:** this is a finite-cache, geometry-conditioned exploratory patch. Do not generalize its yield to the sky or variable-star population. No algorithm change or external data download is planned.

This plan and its reproduction script are committed before reading light curves in the cone.
