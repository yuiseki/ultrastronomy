# Exploratory HATS Patch Plan p401

- **Date:** 2026-12-05. **Mode:** exploratory larger-cone continuation after p400. **Index:** `k=401` (400 completed patches recorded).
- **Motivation:** p400's 0.16° cone yielded 34 eligible stars in 13.45 s with no flags, compared with 0.08° patches p393–p399 averaging 13.9 eligible sources per patch. This post-outcome exploration continues the larger cone once; p400 is not an untouched confirmation sample and no scientific-performance gain is established.
- **Selection:** Rank registry partitions by median eligible `n_searched`, descending then Npix. Search the fixed 0.05° RA/Dec grid within recorded-center bounds expanded by 2°. Require center and 72 radius-0.16° perimeter samples inside the partition and no overlap with any registered cone. Npix 363, 7831, 7605, 5025, and 7832 have no clear point. Npix 4319 follows (median 13 across 53 patches); first clear center `(6.64611°, −5.94420°)`. Yield-conditioned and selection-biased.
- **Data:** existing local ZTF DR24 HATS `[5,0,4319]`, DOI 10.26131/IRSA598; no download planned. Record relative path, size and SHA-256 only.
- **Cone:** RA 6.646110°, Dec −5.944200°, radius 0.16°. Center and 72 perimeter samples map to NESTED HEALPix `[5,0,4319]`; no overlap.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** unchanged frozen `periods2` v2 with daily/lunar alias masking; require `log10 FAP < -5 - log10(401 × 402) - log10(max(n,1))` for eligible `n`.
- **Follow-up:** local alias, brighter-neighbour and clean g-band checks before novelty. Incomplete catalogue search remains `insufficiently_checked`; no candidate is a discovery by this screen alone. No catalogue submission; independent validation needs its own prior plan.
- **Scope:** yield-informed finite-cache exploratory result; not a random sample or an all-sky population estimate.

Commit this plan before reading target light curves.
