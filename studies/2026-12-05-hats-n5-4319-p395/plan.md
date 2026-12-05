# Exploratory HATS Patch Plan p395

- **Date:** 2026-12-05. **Mode:** exploratory; next patch after p394. **Patch index:** `k=395` (394 completed patches recorded).
- **Selection rule:** Rank registry partitions by median eligible `n_searched` across completed patches (including zeros), descending, then Npix. Test a fixed 0.05° RA/Dec grid inside each partition's recorded-center bounds expanded by 2°. Require the center and 72 radius-0.08° perimeter samples to map to the partition and the cone not to overlap any registry cone. Npix 363, 7831, 7605, 5025, and 7832 have no clear point under this rule. Npix 4319 is next (median eligible count 13 across 47 completed patches); selected first clear center `(4.94611°, −6.49420°)`. This selection is informed by past search yield and is selection-biased.
- **Data:** existing local ZTF DR24 HATS partition `[5, 0, 4319]`, DOI 10.26131/IRSA598; no download planned. Save relative path, size and SHA-256, not host path.
- **Cone:** RA 4.946110°, Dec −6.494200°, radius 0.08°. Center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 4319]`; registry overlap is clear.
- **Selection:** ZTF r (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily/lunar alias masking. For eligible `n`, require `log10 FAP < -5 - log10(395 × 396) - log10(max(n, 1))`.
- **Follow-up:** existing local alias, brighter-neighbour, and clean g-band checks precede novelty queries. Incomplete all-catalogue searches remain `insufficiently_checked`; a statistical flag alone is not a discovery.
- **Scope:** yield-informed screen over finite cached data, not a random sky sample or an all-sky population estimate. No catalogue submission; independent validation needs its own prior committed plan.

This plan is committed before reading target light curves.
