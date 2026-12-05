# Exploratory Discovery Plan: Patch `hats-n5-363-p499`

- **Date:** 2026-12-05.
- **Mode:** exploratory continuation; p498 is the last completed patch.
- **Patch index:** `k = 499` in `studies/exploration-registry.json` (498 recorded patches before planning).
- **Selection:** metadata-only local HATS partition inventory and exploration-registry geometry, using the existing seeded selector with seed 499 and radius 0.04°. The selector chose `(RA, Dec) = (70.59389936474824°, +43.92424217184432°)` in Norder=5, Dir=0, Npix=363; its overlap check accepts the cone. Candidate outcomes and light-curve values from previous patches were not used to choose this center. The smaller cone is retained after the documented bounded-selector issue in p477; this patch is geometry-conditioned and its yield is not directly comparable with standard-radius patches.
- **Data source:** reuse the existing local ZTF DR24 HATS partition `hats/ztf_dr24/lc/dataset/Norder=5/Dir=0/Npix=363/part0.snappy.parquet`; no download.
- **Selection cuts:** ZTF r band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** unchanged `periods2` v2 with existing daily/lunar masking. For eligible count `n`, apply the sequential threshold `log10 FAP < -5 - log10(499 × 500) - log10(max(n,1))`.
- **Triage and novelty:** use existing alias, brighter-neighbour, clean g-band, VSX, SIMBAD, VizieR, Gaia DR3 and Pan-STARRS1 checks. Incomplete all-catalogue searches remain `insufficiently_checked`; they do not qualify for ATLAS requests or novelty claims.
- **Scope:** finite-cache, geometry-conditioned exploratory work. Do not generalize yield to the sky or variable-star population. No algorithm change or external time-series download is planned.

This frozen plan and its reproduction script are committed before reading light curves in this cone.
