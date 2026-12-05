# Exploratory Discovery Plan: Patch `hats-n5-4319-p388`

- **Date:** 2026-12-05.
- **Mode:** exploratory discovery; next patch after p387.
- **Patch index:** `k = 388` (387 patches are recorded before this plan).
- **Selection rule:** Use only the existing registry and the already inventoried local Norder=5 partitions. Exclude partitions without any prior eligible searches; among the remainder, order by prior patch count then Npix. For each partition, test a fixed RA/Dec grid at 0.05° spacing within the recorded patch-center bounds expanded by 2°. Select the first grid point whose center and 72 perimeter samples remain in that Npix and whose 0.08° cone has no overlap with any registry cone. Npix 10943, 7832 and 7831 had no clear cone under this geometric rule; Npix 4319 is the first eligible partition with a clear cone. This is an outcome-aware exploration path because it uses prior search counts, and it is not a random or population-representative sample.
- **Data source:** the already-present ZTF DR24 HATS light-curve partition `[5, 0, 4319]`, dataset DOI 10.26131/IRSA598. No download is planned. The reproduction will record the dataset-relative partition path and content hash, not a machine-specific absolute path.
- **Sky cone:** center `(RA, Dec) = (4.500000°, −5.850000°)`, radius `0.08°`. The center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 4319]`; the registry cone-overlap check is clear.
- **Selection:** ZTF `r` band (`filterid = 2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` version 2 with existing daily and lunar alias masking. For eligible count `n`, the sequential threshold is `log10 FAP < -5 - log10(388 × 389) - log10(max(n, 1))`.
- **Follow-up:** apply the existing local alias, brighter-neighbour, and clean g-band checks before novelty queries. Incomplete all-catalogue searches remain `insufficiently_checked`. No candidate is a discovery solely from this screen.
- **Scope:** this is exploratory and selected from a finite local cache using prior search density and geometric availability. It cannot be generalized to the sky or variable-star population.
- **External actions:** no catalogue submission. Any independent validation must follow a separately committed validation plan and the standing ATLAS workflow.

This plan is committed before reading light curves in the cone.
