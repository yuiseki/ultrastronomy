# Exploratory Discovery Plan: Patch `hats-n5-4319-p393`

- **Date:** 2026-12-05.
- **Mode:** exploratory discovery; next patch after p392.
- **Patch index:** `k = 393` (392 patches are recorded before this plan).
- **Selection rule:** Rank Norder=5 partitions in the exploration registry by median eligible `n_searched` across completed patches (including zero-search patches), descending, then Npix ascending. For each partition, test a fixed 0.05° RA/Dec grid inside its recorded patch-center bounds expanded by 2°. Require the center and 72 perimeter samples at radius 0.08° to map to the partition and the cone not to overlap any recorded cone. Npix 363, 7831, 7605, 5025, and 7832 had no eligible location under this rule. Npix 4319 is next, with median `n_searched` 13 across 45 patches; the first eligible point is `(4.69611°, −6.24420°)`. This selection is conditioned on past yields and geometry, so it is exploratory and selection-biased.
- **Data source:** existing local ZTF DR24 HATS partition `[5, 0, 4319]`, dataset DOI 10.26131/IRSA598. No download is planned. Record the dataset-relative path, size, and SHA-256, not a host-specific absolute path.
- **Sky cone:** center `(RA, Dec) = (4.69611°, −6.24420°)`, radius `0.08°`. The center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 4319]`; registry overlap is clear.
- **Selection:** ZTF `r` band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily and lunar alias masking. For eligible count `n`, use `log10 FAP < -5 - log10(393 × 394) - log10(max(n, 1))`.
- **Follow-up:** run existing local alias, brighter-neighbour, and clean g-band checks before novelty queries. Incomplete all-catalogue searches remain `insufficiently_checked`; a statistical flag alone is not a discovery.
- **Scope:** this is a yield-informed exploratory screen over a finite local cache and cannot estimate the all-sky population.
- **External actions:** no catalogue submission. Independent validation requires its own committed validation plan.

This plan is committed before reading light curves in the cone.
