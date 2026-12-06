# Exploratory Discovery Plan: Patch `hats-n5-10239-p657`

- **Date:** `2026-12-06`.
- **Mode/index:** exploratory discovery, `k=657`, the next patch after the 656 entries in the canonical registry.
- **Target selection:** Reuse the already verified local partition `[5,10000,10239]`. Choose center `(RA,Dec)=(135.0°,-1.2°)` and radius `0.08°`. Geometry-only checks map the center and 72 perimeter points to the same NESTED HEALPix pixel and `ExplorationRegistry.check_overlap` reports no overlap with a `0.005°` buffer. The cone fills an unsampled gap between prior p655 and p656 fields; this is a spatially selected follow-on to a known local-data area and not a random or all-sky sample.
- **Data source:** Reuse the MD5-verified local ZTF DR24 HATS partition `[Norder=5, Dir=10000, Npix=10239]`; no download or external API request is planned. Raw Parquet remains outside Git.
- **Selection:** r-band (`filterid=2`), `catflags == 0`, `HMJD < 61041.0`, at least 100 clean epochs, median magnitude 15.5–18.2. This matches the locked selection of p655/p656 and is fixed before reading this cone's light curves.
- **Search:** Existing `periods2` v2 implementation and daily/lunar masks, unchanged. For the realized eligible count `n`, use the sequential threshold `log10(FAP) < -5 - log10(657 × 658) - log10(max(n,1))`. Only this threshold decides survival.
- **Triage and novelty:** Run local alias, brighter-neighbour, and clean-g checks on threshold survivors. Use `ULTRA_OFFLINE=1` to avoid repeating the unchanged VizieR/SIMBAD service failures; surviving candidates remain `insufficiently_checked` and ineligible for ATLAS until complete novelty searches are possible.
- **Resources and reproduction:** Read and compute over the local Parquet only inside `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Set `ULTRA_HATS_DIR=/home/yuiseki/Workspaces/tmp/_datasets/ultrastronomy/hats/ztf_dr24`. The frozen `reproduce.py` is a copy of the p656 search with only patch id and geometry changed.

This plan and its fixed script precede the p657 cone's HATS light-curve query.
