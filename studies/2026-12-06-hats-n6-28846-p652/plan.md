# Exploratory Discovery Plan: Patch `hats-n6-28846-p652`

- **Date:** `2026-12-06`.
- **Mode/index:** exploratory discovery, `k=652` after p651 in the canonical registry.
- **Target selection:** An exploratory metadata-only partition inventory found 4,540 Norder-6 light-curve partitions. The target was chosen among unmapped, overlap-free pixels with 20,000–100,000 manifest rows, `|Dec| ≤ 40°`, and approximate `|Galactic latitude| ≥ 20°`; among eligible pixels it had the highest row count. The row count is only a coarse transfer-size proxy. It does not measure cadence, eligible curves, variables or discovery yield. This spatial selection is biased and not a random all-sky sample.
- **Data source:** ZTF DR24 HATS light curves, partition `[Norder=6, Dir=20000, Npix=28846]`, manifest `num_rows=83,320`. It is absent from the local store. After this plan is pushed, issue one anonymous HEAD request for exact key `s3://ipac-irsa-ztf/ztf/enhanced/dr24/lc/hats/ztf_dr24_lc-hats/dataset/Norder=6/Dir=20000/Npix=28846/part0.snappy.parquet`. Fetch only if its reported size is at most 256 MiB; otherwise stop before transfer and record the stop. Verify the official MD5 from local `lc/md5sums.txt` before placing the single partition under `ULTRA_HATS_DIR`.
- **Sky cone:** center `(RA, Dec)=(260.750000°, -29.000000°)`, radius `0.08°`. Center and 72 perimeter samples map to `[6,20000,28846]`; `ExplorationRegistry.check_overlap` reports no overlap. Approximate Galactic latitude is +37.1°.
- **Selection:** frozen r-band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 clean epochs, median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily/lunar alias masking. For eligible count `n`, require `log10(FAP) < -5 - log10(652 × 653) - log10(max(n, 1))`. No algorithm or threshold changes.
- **Triage/novelty:** local schedule-alias, brighter-neighbour and clean g-band checks. `ULTRA_OFFLINE=1`; no repeated external requests. A survivor without a completed unrestricted all-catalogue search remains `insufficiently_checked`; do not call it new or submit/queue it.
- **Follow-up:** independent data evaluation is separate and requires its own plan committed before reading that data.
- **Resources/reproduction:** any transfer and real-data computation runs under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Only aggregate study outputs enter Git; raw Parquet remains in the local HATS store.

This plan and frozen reproduction script precede the exact-key HEAD request and any read of this partition.
