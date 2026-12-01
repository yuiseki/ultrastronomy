# Exploratory Discovery Plan: Patch `hats-n5-7832-p010` (New Partition `Npix=7832`)

- **Date**: `2026-12-01`
- **Mode**: **Exploratory Discovery** (`exploratory: true`, novelty-first breadth-first)
- **Patch ID**: `hats-n5-7832-p010`
- **Data Source**: MD5-verified local ZTF DR24 HATS Parquet (`Norder=5/Dir=0/Npix=7832/part0.snappy.parquet`, `md5: 8041fcd18308eaf477d7791b67c556a7`)
- **Sky Cone**: `RA = 239.070 deg`, `Dec = -1.210 deg`, `radius = 0.55 deg` (new sky region, >5 deg from `Npix=7831` patches)

## Pre-Registered Selection & Thresholds
1. **Sample**: ZTF DR24 `r`-band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `15.5 <= r_med <= 18.2`.
2. **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars).
3. **Thresholds**:
   - Patch-level Bonferroni: `log10_fap < -(5 + ceil(log10(max(N_patch, 1))))`
   - Cumulative Bonferroni (including `6,629` stars from `p001`–`p009`): `log10_fap < -(5 + ceil(log10(max(6629 + N_patch, 1))))`
4. **Early Zero-Prior Screening**: Local alias/neighbour/`g`-band triage -> live unrestricted VSX (short-circuit within `15"`), SIMBAD (`15"`), VizieR targeted variability catalogues + Arévalo+ 2026 `predInitClass == 'variable'` check + Gaia DR3 (`30"` neighbours) + PS1 DR2.
