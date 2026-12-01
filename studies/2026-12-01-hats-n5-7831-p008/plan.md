# Exploratory Discovery Plan: Patch `hats-n5-7831-p008` (Novelty-First Breadth-First)

- **Date**: `2026-12-01`
- **Mode**: **Exploratory Discovery** (`exploratory: true`, novelty-first breadth-first; running concurrently while ATLAS Task `5424960` processes)
- **Patch ID**: `hats-n5-7831-p008`
- **Data Source**: Local ZTF DR24 HATS Parquet (`Norder=5/Dir=0/Npix=7831/part0.snappy.parquet`, zero download)
- **Sky Cone**: `RA = 243.600 deg`, `Dec = +1.000 deg`, `radius = 0.25 deg` (non-overlapping with `p001`–`p007`, auto-selected from local `Npix=7831` grid)

## Pre-Registered Selection & Thresholds
1. **Sample**: ZTF DR24 `r`-band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `15.5 <= r_med <= 18.2`.
2. **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars).
3. **Thresholds**:
   - Patch-level Bonferroni: `log10_fap < -(5 + ceil(log10(max(N_patch, 1))))`
   - Cumulative Bonferroni (including `5,534` stars from `p001`–`p007`): `log10_fap < -(5 + ceil(log10(max(5534 + N_patch, 1))))`
