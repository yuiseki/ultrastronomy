# Exploratory Discovery Plan: Patch `hats-n5-4319-p389`

- **Date:** 2026-12-05.
- **Mode:** exploratory discovery; next patch after p388.
- **Patch index:** `k = 389` (388 patches are recorded before this plan).
- **Selection rule:** Use the same predeclared registry/cache rule as p388: consider already inventoried Norder=5 partitions with prior eligible searches, ordered by prior patch count and then Npix; search a 0.05° RA/Dec grid within recorded-center bounds expanded by 2°; accept the first cone whose center and 72 perimeter samples stay in the selected Npix and do not overlap any registry cone. Npix 7832 and 7831 have no clear grid cone under this rule. After adding p388 to the registry, the next first clear cone is in Npix 4319. This exploratory selection is conditional on prior search counts and geometry, not random or population-representative.
- **Data source:** the existing ZTF DR24 HATS partition `[5, 0, 4319]`, dataset DOI 10.26131/IRSA598. No download is planned. The reproduction will record the relative partition path and hash, not an absolute machine-specific path.
- **Sky cone:** center `(RA, Dec) = (4.550000°, −6.150000°)`, radius `0.08°`. The center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 4319]`; the registry overlap check is clear.
- **Selection:** ZTF `r` band (`filterid = 2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` version 2 with existing daily and lunar alias masking. For eligible count `n`, the sequential threshold is `log10 FAP < -5 - log10(389 × 390) - log10(max(n, 1))`.
- **Follow-up:** apply existing local alias, brighter-neighbour, and clean g-band checks before novelty queries. Incomplete all-catalogue searches remain `insufficiently_checked`; no candidate is a discovery solely from this screen.
- **Scope:** exploratory and selected from finite cached partitions using historical search density and geometric availability. Do not generalize to the sky or variable-star population.
- **External actions:** no catalogue submission. Independent validation requires its own committed validation plan and the standing ATLAS workflow.

This plan is committed before reading light curves in the cone.
