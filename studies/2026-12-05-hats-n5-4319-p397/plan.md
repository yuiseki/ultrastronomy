# Exploratory HATS Patch Plan p397

- **Date:** 2026-12-05. **Mode:** exploratory; next patch after p396. **Patch index:** `k=397` (396 completed patches recorded).
- **Selection:** Rank registry partitions by median eligible `n_searched` across completed patches, descending then Npix. Search the fixed 0.05° RA/Dec grid inside recorded-center bounds expanded by 2°. Require the center and 72 perimeter samples at radius 0.08° to map to the partition and no overlap with any registered cone. Npix 363, 7831, 7605, 5025, and 7832 had no available grid point. Npix 4319 is next, median eligible count 13 across 49 patches; selected first clear center `(5.04611°, −5.39420°)`. This is yield-conditioned, exploratory, and selection-biased.
- **Data:** existing local ZTF DR24 HATS partition `[5,0,4319]`, DOI 10.26131/IRSA598; no download planned. Record relative path, size, SHA-256, not host path.
- **Cone:** RA 5.046110°, Dec −5.394200°, radius 0.08°. Center and 72 perimeter samples map to NESTED HEALPix `[5,0,4319]`; registry overlap clear.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily/lunar alias masking. Eligible `n` must satisfy `log10 FAP < -5 - log10(397 × 398) - log10(max(n,1))`.
- **Follow-up:** local alias, brighter-neighbour, and clean g-band checks precede novelty checks. Incomplete all-catalogue results remain `insufficiently_checked`; no catalogue submission. Independent validation requires a separately committed plan.
- **Scope:** yield-informed finite-cache screen, not a random sample or an all-sky rate estimate.

Commit this plan before reading target light curves.
