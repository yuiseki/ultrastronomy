# Exploratory Discovery Plan: Patch `hats-n5-5025-p391`

- **Date:** 2026-12-05.
- **Mode:** exploratory discovery; next patch after p390.
- **Patch index:** `k = 391` (390 patches are recorded before this plan).
- **Selection rule:** To raise eligible searches per patch, rank the already inventoried Norder=5 partitions by the median `n_searched` across their recorded patches (including zero-search patches), descending, then Npix. For each partition, test a fixed 0.05° RA/Dec grid in the recorded-center bounds expanded by 2°; select the first center whose 0.08° cone center and 72 perimeter samples remain in the Npix and whose cone does not overlap any registry cone. Npix 363 (median 335.5), 7831 (65), and 7605 (54.5) had no clear grid cone; Npix 5025 (median 46) is the first with one. This selection uses past search yield and geometric availability, so it is explicitly exploratory and biased toward previously productive fields.
- **Data source:** existing local ZTF DR24 HATS partition `[5, 0, 5025]`, dataset DOI 10.26131/IRSA598. No download is planned. Record the relative input path and hash, not a host-specific absolute path.
- **Sky cone:** center `(RA, Dec) = (344.900000°, +16.150000°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 5025]`; the registry overlap check is clear.
- **Selection:** ZTF `r` band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily and lunar alias masking. For eligible count `n`, use `log10 FAP < -5 - log10(391 × 392) - log10(max(n, 1))`.
- **Follow-up:** existing local alias, brighter-neighbour, and clean g-band checks precede novelty checks. Incomplete all-catalogue inventory stays `insufficiently_checked`; a statistical screen alone is not a discovery.
- **Scope:** this tests an efficiency-oriented selection policy on the finite local cache. The result cannot estimate the all-sky variable-star population.
- **External actions:** no catalogue submission. Any independent validation needs a separately committed validation plan.

This plan is committed before reading light curves in the cone.
