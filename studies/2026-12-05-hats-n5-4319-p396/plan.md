# Exploratory HATS Patch Plan p396

- **Date:** 2026-12-05. **Mode:** exploratory; next patch after p395. **Patch index:** `k=396` (395 completed patches recorded).
- **Selection rule:** Rank Norder=5 partitions by median eligible `n_searched` among completed registry patches, descending then Npix. Test a fixed 0.05° RA/Dec grid within recorded patch-center bounds expanded by 2°. Require center and 72 radius-0.08° perimeter samples within the partition and no overlap with registered cones. Npix 363, 7831, 7605, 5025, and 7832 had none. Npix 4319 is next (median eligible count 13.0 across 48 patches); first clear center `(4.94611°, −5.69420°)`. Yield-conditioned and selection-biased.
- **Data:** existing local ZTF DR24 HATS `[5,0,4319]`, DOI 10.26131/IRSA598; no download. Record relative path, size, SHA-256 only.
- **Cone:** RA 4.946110°, Dec −5.694200°, radius 0.08°. Center and 72 perimeter samples map to NESTED HEALPix `[5,0,4319]`; registry overlap clear.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily/lunar alias masking; require `log10 FAP < -5 - log10(396 × 397) - log10(max(n,1))` for eligible count `n`.
- **Follow-up:** local alias, brighter-neighbour, clean g-band checks before novelty. Incomplete all-catalogue searches remain `insufficiently_checked`; a flag is not a discovery. Independent validation needs its own committed plan; no catalogue submission.
- **Scope:** exploratory yield-informed screen on finite cached data, not a random or all-sky population sample.

This plan is committed before reading target light curves.
