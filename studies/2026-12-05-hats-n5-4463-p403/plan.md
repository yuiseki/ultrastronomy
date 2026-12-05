# Exploratory HATS Patch Plan p403

- **Date:** 2026-12-05. **Mode:** exploratory continuation. **Index:** `k=403` (402 completed patches recorded).
- **Motivation:** continue breadth-first discovery using the frozen `periods2` v2 search. Recent larger-cone trials in p400–p402 were sparse and selected by available geometry; this patch continues the finite-cache exploratory comparison, not an untouched confirmation.
- **Selection:** rank registry partitions by median prior `n_searched`, descending then Npix. On a fixed 0.05° RA/Dec grid spanning each partition's recorded patch-center bounds expanded by 2°, choose the first center whose center and 72 perimeter samples at radius 0.16° map to that partition and whose cone does not overlap a registered cone. Geometry-only selection found no clear center in Npix 363, 7831, 7605, 5025, 7832, or 4319. Npix 4463 was next (median 11 across 46 patches); selected center `(28.900000°, +3.478030°)`. Selection is conditioned on prior yields and cached footprint, and is not representative of the sky.
- **Data:** existing local ZTF DR24 HATS `[5,0,4463]`, DOI 10.26131/IRSA598; reuse only, no download. Record the partition-relative path, size and SHA-256 after the plan is committed.
- **Cone:** RA 28.900000°, Dec +3.478030°, radius 0.16°. The center and 72 perimeter samples map to NESTED HEALPix `[5,0,4463]`; the cone has no registered overlap.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** unchanged frozen `periods2` v2 with daily/lunar alias masking. For `n` eligible sources, retain only `log10 FAP < -5 - log10(403 × 404) - log10(max(n,1))`.
- **Follow-up:** run local alias, brighter-neighbour and clean g-band checks before novelty checks; incomplete catalogue searches remain `insufficiently_checked`. No catalogue submission. Independent validation requires its own plan committed before reading that data.
- **Scope:** finite-cache, yield-conditioned exploratory sample. Report eligible searches, flags, novelty outcomes and elapsed time; do not interpret them as an all-sky rate.

This plan is committed before querying target light curves.
