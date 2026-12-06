# Exploratory Discovery Plan: Patch `hats-n5-6087-p650`

- **Date:** `2026-12-06`.
- **Mode:** Exploratory discovery; patch index `k = 650` after p649 in `studies/exploration-registry.json`.
- **Data source:** ZTF DR24 HATS light curves, partition `[Norder=5, Dir=0, Npix=6087]`. This partition is not present in the local HATS store; only this single published partition will be fetched, verified against the local DR24 `md5sums.txt`, and stored under the existing `ULTRA_HATS_DIR`. No other partition is downloaded. The metadata inventory lists 931,706 rows; this row count is used only as a storage/search-area selection proxy, not as a count of eligible stars or variables.
- **Sky cone:** center `(RA, Dec) = (93.000000°, +25.000000°)`, radius `0.08°`. The center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 6087]`; `ExplorationRegistry.check_overlap` returns no prior cone overlap.
- **Selection:** frozen r-band (`filterid=2`) pipeline, `catflags == 0`, `hmjd < 61041.0`, at least 100 clean epochs, median magnitude 15.5–18.2.
- **Search:** `periods2` v2 with the existing daily/lunar alias mask; no algorithm changes. For each eligible count `n`, the survival rule is `log10(FAP) < -5 - log10(650 × 651) - log10(max(n, 1))`.
- **Triage and novelty:** local schedule-alias, brighter-ZTF-neighbour and clean g-band checks precede novelty checks. This run uses `ULTRA_OFFLINE=1`: it will not repeat external catalogue requests. A survivor without a completed unrestricted all-catalogue search remains `insufficiently_checked`; no such object can be called new or sent to ATLAS.
- **Selection limits:** the partition was selected from the unrepresented Norder 5 HATS inventory by availability, non-overlap and published row count, with a cone at a moderate Galactic latitude. This is an exploratory, selection-biased sample; its yield does not estimate an all-sky population rate.
- **Reproduction:** set `ULTRA_HATS_DIR` to the existing local ZTF DR24 store. Fetch only the specified `lc/dataset/Norder=5/Dir=0/Npix=6087/part0.snappy.parquet` object from the public HATS release, verify its MD5 using the release manifest, then run `reproduce.py` under an 8 GiB memory cap, no swap, and a 400% CPU quota with `ULTRA_OFFLINE=1`.

This plan and its frozen reproduction script are committed before fetching or reading the selected partition.
