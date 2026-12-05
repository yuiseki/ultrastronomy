# Exploratory HATS Patch Plan p400

- **Date:** 2026-12-05. **Mode:** exploratory strategy comparison; next after p399. **Index:** `k=400` (399 completed patches recorded).
- **Motivation:** p388–p399 searched 187 eligible sources in twelve 0.08° cones and produced no flags. To test whether larger sky coverage improves candidate yield per patch without changing the frozen period algorithm, this plan sets radius to 0.16°. This is a post-outcome exploratory design; earlier results are retained unchanged and cannot serve as an untouched confirmation sample.
- **Selection rule:** Rank Norder=5 registry partitions by median eligible `n_searched` across completed patches, descending then Npix. Search the fixed 0.05° RA/Dec grid in recorded-center bounds expanded by 2°. Require center and 72 perimeter samples at radius 0.16° within the partition and no overlap with any registered cone. Npix 363, 7831, 7605, 5025, and 7832 have no clear location. Npix 4319 follows (median 12.5 eligible across 52 patches); first clear center `(5.34611°, −6.69420°)`. The selection is yield-conditioned and biased.
- **Data:** existing local ZTF DR24 HATS `[5,0,4319]`, DOI 10.26131/IRSA598; no download. Record relative path, size and SHA-256 only.
- **Cone:** RA 5.346110°, Dec −6.694200°, radius 0.16°. Center and 72 perimeter samples map to NESTED HEALPix `[5,0,4319]`; no registered cone overlaps.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** unchanged frozen `periods2` v2 with daily/lunar alias masking. For eligible `n`, require `log10 FAP < -5 - log10(400 × 401) - log10(max(n,1))`.
- **Follow-up:** existing local alias, brighter-neighbour and clean g-band checks before novelty. Incomplete catalogue searches remain `insufficiently_checked`. A flag alone is not discovery; no catalogue submission; independent validation requires a separate committed plan.
- **Scope:** exploratory comparison of cone size on a finite, biased local cache. It cannot estimate population rates and is not a confirmed comparison with an untouched sample.

Commit this plan before reading target light curves.
