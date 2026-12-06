# Exploratory Discovery Plan: Patch `hats-n5-10239-p656`

- **Date:** `2026-12-06`.
- **Mode/index:** exploratory discovery, `k=656` after p655 in the canonical registry.
- **Target selection:** Continue in the already verified local partition `[5,10000,10239]`. p655 showed 41 eligible curves in a 0.08° cone; for this exploratory follow-on, choose a separate central cone to sample more of this partition in one run and improve eligible searches per setup. Geometry-only checks selected center `(RA,Dec)=(135.0°,-0.35°)` and radius `0.25°`: all 72 perimeter points stay in the same HEALPix pixel, the registry overlap check with a `0.005°` buffer returns none, and larger trial radii at this center cross partition boundaries. This reuses p655's data-selected region and is spatially/cadence biased; neither patch estimates an all-sky population rate.
- **Data source:** Reuse the already MD5-verified local ZTF DR24 HATS partition `[Norder=5, Dir=10000, Npix=10239]`, recorded in [p655's input manifest](../2026-12-06-hats-n5-10239-p655/input-manifest.json). No download or external request is planned.
- **Sky cone:** center `(RA,Dec)=(135.000000°,-0.350000°)`, radius `0.25°`; center and 72 perimeter samples map to `[5,10000,10239]`. Registry overlap check returns none.
- **Selection:** frozen r-band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 clean epochs, median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily/lunar alias masks, unchanged. For eligible count `n`, require `log10(FAP) < -5 - log10(656 × 657) - log10(max(n,1))`.
- **Triage/novelty:** local alias, brighter-neighbour and clean-g checks first. `ULTRA_OFFLINE=1` avoids repeated VizieR/SIMBAD calls during the documented CDS service incident. Any locally surviving signal remains `insufficiently_checked`; no ATLAS request without completed novelty checks.
- **Resources/reproduction:** real-data query runs under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Raw HATS Parquet stays outside Git. Reproduction uses `ULTRA_HATS_DIR=/home/yuiseki/Workspaces/tmp/_datasets/ultrastronomy/hats/ztf_dr24`.

This plan and its frozen script precede the p656 light-curve read.
