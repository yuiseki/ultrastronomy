# Exploratory Discovery Plan: Patch `hats-n5-4341-p501`

- **Date:** `2026-12-05`.
- **Mode:** exploratory discovery; patch 501 in `studies/exploration-registry.json`.
- **Patch index:** `k = 501` (500 patches are registered at plan time).
- **Selection:** the local-only automatic chooser failed to find a non-overlapping cone after 50,000 proposals in each currently available partition. A retrospective 0.05-degree coordinate-grid audit found no free cone in seven locally available partitions with nonzero searched counts; this finite grid does not prove continuous saturation. The only sampled free local cone lies in Npix 10943, where all five recorded patches have zero eligible searches. To make progress without reusing those areas, select the adjacent, not-yet-local NESTED HEALPix tile geometrically at `(RA, Dec) = (3.500000°, -5.000000°)`, Norder 5 / Dir 0 / Npix 4341. Its center and 72-point 0.08-degree perimeter all map to Npix 4341, and the registry reports no overlap. No target-tile light-curve or object rows were inspected for this selection.
- **Data:** one ZTF DR24 HATS `lc` Parquet partition, key `ztf/enhanced/dr24/lc/dataset/Norder=5/Dir=0/Npix=4341/part0.snappy.parquet`. After this plan is committed, inspect the exact object's content length. Download this single object only if it is at most 256 MiB; otherwise stop before transfer and record the size. Verify and record the official source checksum when available, plus local SHA-256. Do not fetch neighboring partitions or auxiliary bulk data.
- **Sky cone:** center `(3.500000°, -5.000000°)`, radius `0.08°`.
- **Selection:** clean ZTF `r` band (`filterid = 2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** unchanged `periods2` version 2 with daily and lunar alias masking. For eligible count `n`, the frozen survival threshold is `log10(FAP) < -5 - log10(501 × 502) - log10(max(n, 1))`.
- **Checks:** after the search, apply the recorded local alias, brighter-neighbor, and clean `g`-band checks. Any survivor remains `insufficiently_checked` unless a complete unrestricted VizieR inventory is obtained along with the required VSX and SIMBAD checks. The known metadata-route timeouts are not grounds for repeated identical calls; stop a route after one timeout in this patch and record the failure.
- **Independent validation:** no ATLAS request in this patch. A survivor with incomplete novelty remains ineligible under the repository rules. No catalogue submission or account action.
- **Interpretation:** exploratory yield from one adjacent tile is position-selected near a previously searched ZTF field. It cannot be generalized to the sky population. No candidate is promoted or called a discovery without independent evidence and completed novelty checks.

The plan and exact reproduction script are committed before requesting or reading any target-tile data.
