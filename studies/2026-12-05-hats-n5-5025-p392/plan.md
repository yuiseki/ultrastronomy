# Exploratory Discovery Plan: Patch `hats-n5-5025-p392`

- **Date:** 2026-12-05.
- **Mode:** exploratory discovery; next patch after p391.
- **Patch index:** `k = 392` (391 patches are recorded before this plan).
- **Selection rule:** Rank Norder=5 partitions represented in the exploration registry by the median eligible `n_searched` across their completed patches (including zero-search patches), descending, then Npix ascending. In each partition, test a fixed 0.05° RA/Dec grid within recorded patch-center bounds expanded by 2°. A center is eligible only if the center and 72 perimeter samples at radius 0.08° all map to that Npix and the cone does not overlap any registry cone. The current registry ranks Npix 363, 7831, 7605, 5025 first; the first three had no eligible grid point. The selected first clear location is Npix 5025 at `(344.96017°, +17.64508°)`. This selection reuses past search yield and geometry, so it is exploratory and strongly selection-biased; it cannot estimate sky-wide rates.
- **Data source:** existing local ZTF DR24 HATS partition `[5, 0, 5025]`, dataset DOI 10.26131/IRSA598. No download is planned. Record the dataset-relative path, size and SHA-256, not a host-specific absolute path.
- **Sky cone:** center `(RA, Dec) = (344.96017°, +17.64508°)`, radius `0.08°`. The center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 5025]`; registry overlap is clear.
- **Selection:** ZTF `r` band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily and lunar alias masking. For eligible count `n`, use `log10 FAP < -5 - log10(392 × 393) - log10(max(n, 1))`.
- **Follow-up:** run the existing local alias, brighter-neighbour, and clean g-band checks before novelty queries. Incomplete all-catalogue searches remain `insufficiently_checked`; a statistical flag alone is not a discovery.
- **Scope:** this exploratory patch tests a yield-informed geometry rule on finite cached partitions; outcomes cannot be generalized to the sky or variable-star population.
- **External actions:** no catalogue submission. Independent validation requires its own committed validation plan.

This plan is committed before reading light curves in the cone.
