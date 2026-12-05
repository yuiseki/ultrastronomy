# Exploratory HATS Patch Plan p405

- **Date:** 2026-12-05. **Mode:** exploratory continuation at 0.08° radius. **Index:** `k=405` (404 completed patches recorded).
- **Motivation:** p404's smaller cone searched 14 eligible light curves in 6.11 s with no threshold flags. Continue at the same radius to sample another unsearched part of the next-ranked viable partition; this remains a yield-conditioned exploratory comparison, not an untouched confirmation.
- **Selection:** rank registry partitions by median prior `n_searched`, descending then Npix. On the fixed 0.05° RA/Dec grid spanning each partition's recorded patch-center bounds expanded by 2°, choose the first center whose center and 72 perimeter samples at radius 0.08° map to that partition and whose cone does not overlap a registered cone. No center was available in Npix 363, 7831, 7605, 5025 or 7832; Npix 4319 is next (55 patches, median 13). The next eligible grid center is `(5.896110°, -6.444200°)`. This selection is conditioned on prior yield and recorded geometry, not representative of the sky.
- **Data:** existing local ZTF DR24 HATS `[5,0,4319]`, DOI 10.26131/IRSA598; reuse only, no download. Record the partition-relative path, size and SHA-256 after committing this plan.
- **Cone:** RA 5.896110°, Dec -6.444200°, radius 0.08°. The center and 72 perimeter samples map to NESTED HEALPix `[5,0,4319]`; the cone has no registered overlap.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** unchanged frozen `periods2` v2 with daily/lunar alias masking. For `n` eligible sources, retain only `log10 FAP < -5 - log10(405 × 406) - log10(max(n,1))`.
- **Follow-up:** run local alias, brighter-neighbour and clean g-band checks before novelty checks; incomplete catalogue searches remain `insufficiently_checked`. No catalogue submission. Independent validation requires its own plan committed before reading that data.
- **Scope:** finite-cache, yield-conditioned exploratory sample. Report eligible searches, flags, novelty outcomes and elapsed time; do not generalize to an all-sky rate.

This plan is committed before querying target light curves.
