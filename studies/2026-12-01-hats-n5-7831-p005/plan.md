# Exploratory Discovery Plan: Patch `hats-n5-7831-p005` (Bright-to-Medium Novelty-First)

- **Date**: `2026-12-01`
- **Mode**: **Exploratory Discovery** (`exploratory: true`, novelty-first breadth-first)
- **Patch ID**: `hats-n5-7831-p005`
- **Data Source**: Local ZTF DR24 HATS Parquet (`Norder=5/Dir=0/Npix=7831/part0.snappy.parquet`, zero download)
- **Sky Cone**: `RA = 244.650 deg`, `Dec = +1.950 deg`, `radius = 0.35 deg` (non-overlapping with `p001`–`p004`; nearest separation `0.761 deg > 0.57 deg`)

## Pre-Registered Selection, Thresholds & Novelty Rules

1. **Sample**: All ZTF DR24 `r`-band (`filterid = 2`) stars inside the cone with strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, and **`13.5 <= r_med <= 18.0`**.
2. **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars).
3. **Thresholds**:
   - Patch-level Bonferroni: `log10_fap < -(5 + ceil(log10(max(N_patch, 1))))`
   - Cumulative Bonferroni (including `2,588` stars from `p001`–`p004`): `log10_fap < -(5 + ceil(log10(max(2588 + N_patch, 1))))`
4. **Breadth-First Triage & Zero-Prior Screening**:
   - Cheap local checks (`near_alias_2pct`, `1.0" < sep <= 5.0"` brighter neighbour, local ZTF `g`-band `catflags == 0`).
   - Early external checks for local survivors: unrestricted live VSX (`60"`, short-circuit if match within `15"`), SIMBAD (`15"`), VizieR targeted variability catalogues, unrestricted VizieR `5"` all-catalogue inventory, Gaia DR3, and anonymous PS1 DR2.
