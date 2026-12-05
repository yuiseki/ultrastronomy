# Exploratory HATS Patch Plan p402

- **Date:** 2026-12-05. **Mode:** exploratory larger-cone continuation after p401. **Index:** `k=402` (401 completed patches recorded).
- **Motivation:** p400–p401's two 0.16° cones searched 79 eligible stars in 33.03 s with no flags. Larger cones raise searched stars per patch but so far have not improved eligible searches per wall second versus p393–p399. This is a post-outcome exploratory screen, not an untouched confirmation.
- **Selection:** Rank registry partitions by median eligible `n_searched`, descending then Npix. Search fixed 0.05° RA/Dec grid in recorded-center bounds expanded by 2°. Require center and 72 perimeter samples at radius 0.16° within the partition and no overlap with registered cones. Npix 363, 7831, 7605, 5025, 7832 and 4319 had no clear location. Npix 4463 follows (median 11 across 45 patches); first clear center `(28.70000°, +4.07803°)`. Yield-conditioned and selection-biased.
- **Data:** existing local ZTF DR24 HATS `[5,0,4463]`, DOI 10.26131/IRSA598; no download. Record relative path, size and SHA-256 only.
- **Cone:** RA 28.700000°, Dec +4.078030°, radius 0.16°. Center and 72 perimeter samples map to NESTED HEALPix `[5,0,4463]`; no overlap.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** unchanged frozen `periods2` v2 with daily/lunar alias masking; require `log10 FAP < -5 - log10(402 × 403) - log10(max(n,1))` for eligible `n`.
- **Follow-up:** local alias, brighter-neighbour, clean g-band checks before novelty; incomplete catalogue searches remain `insufficiently_checked`. No catalogue submission. Independent validation needs its own committed plan.
- **Scope:** finite-cache exploratory comparison, conditioned on prior yield and geometry; not a random or all-sky sample.

Commit this plan before reading target light curves.
