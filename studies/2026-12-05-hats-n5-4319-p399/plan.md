# Exploratory HATS Patch Plan p399

- **Date:** 2026-12-05. **Mode:** exploratory; next after p398. **Index:** `k=399` (398 completed patches recorded).
- **Selection:** Rank registry partitions by median eligible `n_searched`, descending then Npix. Search the fixed 0.05° RA/Dec grid within each partition's recorded-center bounds expanded by 2°. Require center and 72 radius-0.08° perimeter points inside the partition and no overlap with registered cones. Npix 363, 7831, 7605, 5025, and 7832 had no clear location. Npix 4319 follows (median 13 eligible across 51 patches); selected first clear center `(5.09611°, −6.34420°)`. The yield-conditioned selection is exploratory and biased.
- **Data:** existing local ZTF DR24 HATS `[5,0,4319]`, DOI 10.26131/IRSA598; no download. Save relative path, size and SHA-256 only.
- **Cone:** RA 5.096110°, Dec −6.344200°, radius 0.08°. Center and 72 perimeter samples map to NESTED HEALPix `[5,0,4319]`; no registry overlap.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily/lunar alias masking; require `log10 FAP < -5 - log10(399 × 400) - log10(max(n,1))` for eligible `n`.
- **Follow-up:** local alias, brighter-neighbour and clean g-band checks before novelty; incomplete all-catalogue checks remain `insufficiently_checked`. A flag alone is not a discovery; no catalogue submission; independent validation needs a separate committed plan.
- **Scope:** finite-cache, yield-informed exploratory screen, not a random sky sample or all-sky rate estimate.

Commit this plan before reading target light curves.
