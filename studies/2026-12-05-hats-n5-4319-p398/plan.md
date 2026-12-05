# Exploratory HATS Patch Plan p398

- **Date:** 2026-12-05. **Mode:** exploratory; next after p397. **Index:** `k=398` (397 patches completed).
- **Selection:** Rank registry partitions by median eligible `n_searched`, descending then Npix. Search a fixed 0.05° RA/Dec grid within each partition's recorded-center bounds expanded by 2°. Require center and 72 perimeter samples at radius 0.08° inside the partition and no cone overlap. Npix 363, 7831, 7605, 5025, and 7832 had no clear location. Npix 4319 follows (median 13 eligible over 50 patches); first clear center `(5.09611°, −6.59420°)`. This conditions on prior yields and is selection-biased.
- **Data:** existing local ZTF DR24 HATS `[5,0,4319]`, DOI 10.26131/IRSA598; no download. Record relative path, size and SHA-256 only.
- **Cone:** RA 5.096110°, Dec −6.594200°, radius 0.08°. Center and 72 perimeter samples map to NESTED HEALPix `[5,0,4319]`; registry overlap clear.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily/lunar alias masking; require `log10 FAP < -5 - log10(398 × 399) - log10(max(n,1))` for eligible count `n`.
- **Follow-up:** local alias, brighter-neighbour and clean g-band checks before novelty; incomplete all-catalogue searches remain `insufficiently_checked`; no catalogue submission. Independent validation needs a separately committed plan.
- **Scope:** exploratory yield-informed finite-cache screen, not a random sample or an all-sky population estimate.

Commit this plan before reading target light curves.
