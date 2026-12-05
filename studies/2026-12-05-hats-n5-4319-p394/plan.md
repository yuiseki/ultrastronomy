# Exploratory HATS Patch Plan p394

- **Date:** 2026-12-05. **Mode:** exploratory; next patch after p393. **Patch index:** `k=394` (393 completed patches recorded).
- **Selection rule:** Rank registry partitions by median eligible `n_searched` across completed patches (including zeros), descending, then Npix. Search the fixed 0.05° RA/Dec grid inside each partition's recorded-center bounds expanded by 2°. Require the center and 72 radius-0.08° perimeter samples to map to the partition and have no overlap with any registry cone. Npix 363, 7831, 7605, 5025, and 7832 have no clear grid point under this rule. Npix 4319 is next (median `n_searched` 13.5 across 46 patches); the first clear center is `(4.69611°, −5.84420°)`. Prior-yield selection is exploratory and selection-biased.
- **Data:** existing local ZTF DR24 HATS partition `[5, 0, 4319]`, DOI 10.26131/IRSA598; no download planned. Store relative path, size and SHA-256, not a host path.
- **Cone:** RA 4.696110°, Dec −5.844200°, radius 0.08°. Center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 4319]`; registry overlap is clear.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily/lunar alias masking. For eligible `n`, require `log10 FAP < -5 - log10(394 × 395) - log10(max(n, 1))`.
- **Follow-up:** existing local alias, brighter-neighbour and clean g-band checks before novelty queries. Incomplete all-catalogue searches remain `insufficiently_checked`; a statistical flag alone is not a discovery.
- **Scope:** yield-informed screen on finite cached data; not a random sky sample and not an estimate of the all-sky population. No catalogue submission. Independent validation needs its own prior committed plan.

This plan is committed before reading target light curves.
