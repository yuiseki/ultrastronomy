# Exploratory HATS Patch Plan p404

- **Date:** 2026-12-05. **Mode:** exploratory continuation with a smaller cone. **Index:** `k=404` (403 completed patches recorded).
- **Motivation:** p400–p403 used 0.16° cones. The registry-only geometry search found no further non-overlapping 0.16° cone in the previously productive partitions; the only next one was in Npix 10943, where the five recorded patches have median `n_searched=0`. Test the already-used 0.08° patch scale in the next-ranked viable partition. This is an exploratory strategy comparison, not a preselected confirmation.
- **Selection:** rank registry partitions by median prior `n_searched`, descending then Npix. On a fixed 0.05° RA/Dec grid spanning each partition's recorded patch-center bounds expanded by 2°, choose the first center whose center and 72 perimeter samples at radius 0.08° map to that partition and whose cone does not overlap a registered cone. No 0.08° center was available in Npix 363, 7831, 7605, or 5025. The first available center is in Npix 4319 (54 patches, median 13): `(6.046110°, -6.694200°)`. This selection is conditioned on prior yield and recorded geometry, not representative of the sky.
- **Data:** existing local ZTF DR24 HATS `[5,0,4319]`, DOI 10.26131/IRSA598; reuse only, no download. Record the partition-relative path, size and SHA-256 after committing this plan.
- **Cone:** RA 6.046110°, Dec -6.694200°, radius 0.08°. The center and 72 perimeter samples map to NESTED HEALPix `[5,0,4319]`; the cone has no registered overlap.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** unchanged frozen `periods2` v2 with daily/lunar alias masking. For `n` eligible sources, retain only `log10 FAP < -5 - log10(404 × 405) - log10(max(n,1))`.
- **Follow-up:** run local alias, brighter-neighbour and clean g-band checks before novelty checks; incomplete catalogue searches remain `insufficiently_checked`. No catalogue submission. Independent validation requires its own plan committed before reading that data.
- **Scope:** finite-cache, yield-conditioned exploratory sample. Report eligible searches, flags, novelty outcomes and elapsed time; do not generalize to an all-sky rate.

This plan is committed before querying target light curves.
