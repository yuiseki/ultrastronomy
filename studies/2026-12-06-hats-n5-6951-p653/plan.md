# Exploratory Discovery Plan: Patch `hats-n5-6951-p653`

- **Date:** `2026-12-06`.
- **Mode/index:** exploratory discovery, `k=653` after p652 in the canonical registry.
- **Target selection:** From the published HATS `partition_info.csv`, select an unrepresented, registry-nonoverlapping Norder-5 pixel with the largest row count ≤250,000, `|Dec|≤40°`, and approximate `|Galactic latitude|≥20°`. This chose Npix 6951 (249,548 manifest rows), center RA 177°, Dec +10°; the criterion is a coarse storage proxy only. It is not an estimate of eligible stars, cadence, variables or yield. Selection is biased. p650–p652 showed that row counts alone do not guarantee useful cadence or coverage.
- **Data source:** ZTF DR24 HATS light curves `[Norder=5, Dir=0, Npix=6951]`, absent locally. After pushing this plan, issue one anonymous HEAD request for `s3://ipac-irsa-ztf/ztf/enhanced/dr24/lc/hats/ztf_dr24_lc-hats/dataset/Norder=5/Dir=0/Npix=6951/part0.snappy.parquet`. Download only if Content-Length ≤256 MiB, otherwise stop before transfer. Verify official MD5 from existing local `lc/md5sums.txt` before atomic placement under `ULTRA_HATS_DIR`.
- **Sky cone:** center `(177.000000°, +10.000000°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `[5,0,6951]`; registry overlap check returns none. Approximate Galactic latitude +53.3°.
- **Selection:** unchanged frozen r-band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, ≥100 clean epochs, median magnitude 15.5–18.2.
- **Search:** `periods2` v2 with existing daily/lunar alias masking. For eligible count `n`, require `log10(FAP) < -5 - log10(653 × 654) - log10(max(n,1))`. No algorithm changes.
- **Triage/novelty:** local alias, brighter-ZTF-neighbour and clean g-band checks first. Run with `ULTRA_OFFLINE=1` to avoid repeating incomplete external catalogue calls. Incomplete all-catalogue novelty remains `insufficiently_checked`; no discovery claim or ATLAS queue action.
- **Resources/reproduction:** any data transfer and real-data query uses `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Raw HATS data stay outside Git.

This plan and frozen script precede the exact-object HEAD request, transfer and any light-curve read.
