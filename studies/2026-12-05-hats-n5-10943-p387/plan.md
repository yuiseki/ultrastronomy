# Exploratory Discovery Plan: Patch `hats-n5-10943-p387`

- **Date:** 2026-12-05.
- **Mode:** Exploratory discovery; next patch after p386.
- **Patch index:** `k = 387` in `studies/exploration-registry.json` (386 patches recorded before planning).
- **Selection rule:** From already-present local Norder=5 light-curve partitions, select the one with the fewest previously recorded patches; break ties by ascending Npix. At planning time the selected partition, Npix 10943, had four patches, fewer than each other locally present partition. In that partition, choose the first deterministic 0.08-degree cone from the fixed offset sequence around a prior center that stays entirely inside the partition and does not overlap any recorded cone. This uses registry and partition metadata only, not light-curve outcomes.
- **Data source:** ZTF DR24 light curves in the existing local HATS store, relative partition `lc/dataset/Norder=5/Dir=10000/Npix=10943/part0.snappy.parquet` (dataset DOI 10.26131/IRSA598). No download is planned.
- **Sky cone:** center `(RA, Dec) = (191.543205°, -32.322354°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `[5, 10000, 10943]`; registry overlap check is clear. The nearest existing patch is p019 in this same partition, 0.30° away.
- **Selection:** ZTF `r` band (`filterid = 2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** Frozen `periods2` version 2 with the existing daily and lunar alias masking. Survival threshold is the sequential rule for k=387 and eligible count n: `log10 FAP < -5 - log10(387 × 388) - log10(max(n, 1))`.
- **Follow-up:** Apply the existing local alias, brighter-neighbour, and clean g-band checks before novelty checks. Only survivors that satisfy the full novelty search may be prioritized for independent validation; incomplete catalogue searches remain `insufficiently_checked`.
- **Scope:** This patch is selected from the finite local cache and has a field/coverage selection bias. Its result will not be generalized to the full sky or to the variable-star population.
- **External actions:** No catalogue submission. Any ATLAS request must meet the repository workflow and use only a previously committed validation plan.

This plan is committed before querying light curves in the cone.
