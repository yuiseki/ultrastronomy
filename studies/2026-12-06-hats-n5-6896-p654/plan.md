# Exploratory Discovery Plan: Patch `hats-n5-6896-p654`

- **Date:** `2026-12-06`; next registry index `k=654` after p653.
- **Target selection:** Use the release metadata to select an unrepresented, registry-nonoverlapping Norder-5 pixel with 180,000–260,000 rows, `|Dec|≤40°`, approximate `30°≤|b|≤45°`, and the highest row count among those satisfying the criteria. This selected Npix 6896 (258,608 manifest rows), approximate center `(RA,Dec)=(157.5°,10.0°)`. Row count is a download-planning proxy only, not cadence or candidate yield. The metadata-based spatial selection is exploratory and biased.
- **Data source:** ZTF DR24 HATS light curves `[5,0,6896]`, absent locally. After this plan is pushed, issue one anonymous HEAD request for exact object `s3://ipac-irsa-ztf/ztf/enhanced/dr24/lc/hats/ztf_dr24_lc-hats/dataset/Norder=5/Dir=0/Npix=6896/part0.snappy.parquet`; fetch only if size ≤256 MiB. Verify release MD5 from the existing local `lc/md5sums.txt` before atomic placement under `ULTRA_HATS_DIR`; otherwise stop without transfer.
- **Sky cone:** `(RA,Dec)=(157.500000°, +10.000000°)`, radius 0.08°. Center and 72 perimeter samples map to `[5,0,6896]`; registry overlap check returns no matches. Approximate Galactic latitude +36.3°.
- **Selection:** Frozen r-band (`filterid=2`), `catflags == 0`, `hmjd < 61041`, at least 100 clean epochs and median magnitude 15.5–18.2.
- **Search:** Frozen `periods2` v2, current daily/lunar alias masks unchanged; for `n` eligible curves require `log10(FAP) < -5 - log10(654 × 655) - log10(max(n,1))`.
- **Triage/novelty:** Local alias, brighter-neighbour and clean-g checks first. `ULTRA_OFFLINE=1` avoids repeated external catalogue requests. Incomplete all-catalogue coverage means `insufficiently_checked`; no new-object claim or ATLAS queue action.
- **Resources:** Any data transfer or real-data analysis runs under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`; raw Parquet remains outside Git.

This plan and script are committed before the exact-object HEAD request, transfer, and any light-curve read.
