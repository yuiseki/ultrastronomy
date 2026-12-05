# Exploratory Discovery Plan: Patch `hats-n5-4463-p390`

- **Date:** 2026-12-05.
- **Mode:** exploratory discovery; next patch after p389.
- **Patch index:** `k = 390` (389 patches are recorded before this plan).
- **Selection rule:** Continue the p388/p389 geometry-only rule: among already inventoried Norder=5 partitions with prior eligible searches, sort by recorded patch count and then Npix. Search the 0.05° RA/Dec grid inside recorded patch-center bounds expanded by 2°; choose the first cone whose center and 72 perimeter samples remain in the partition and do not overlap any registry cone. Npix 7832 and 7831 have no clear cone under this rule; Npix 4463 is the first with a clear cone. This search path conditions on prior exploration density and is not random or population-representative.
- **Data source:** existing local ZTF DR24 HATS partition `[5, 0, 4463]`, dataset DOI 10.26131/IRSA598. No download is planned. The reproduction records the dataset-relative path and file hash, not an absolute host path.
- **Sky cone:** center `(RA, Dec) = (26.900000°, +3.600000°)`, radius `0.08°`. The center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 4463]`; the registry overlap check is clear.
- **Selection:** ZTF `r` band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily and lunar alias masking. For eligible count `n`, use `log10 FAP < -5 - log10(390 × 391) - log10(max(n, 1))`.
- **Follow-up:** run the existing local alias, brighter-neighbour and clean g-band checks before novelty queries. Incomplete all-catalogue searches remain `insufficiently_checked`; a screen flag alone is not a discovery.
- **Scope:** exploratory, local-cache selected, and outcome-aware through prior search counts. No inference to the full sky or variable-star population.
- **External actions:** no catalogue submission; independent validation requires its own committed validation plan.

This plan is committed before reading light curves in the cone.
