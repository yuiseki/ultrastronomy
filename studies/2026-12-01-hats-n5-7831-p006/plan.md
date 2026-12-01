# Exploratory Discovery Plan: Patch `hats-n5-7831-p006` (Novelty-Sweet-Spot `15.5–18.2 mag`)

- **Date**: `2026-12-01`
- **Mode**: **Exploratory Discovery** (`exploratory: true`, novelty-first breadth-first)
- **Patch ID**: `hats-n5-7831-p006`
- **Data Source**: Local ZTF DR24 HATS Parquet (`Norder=5/Dir=0/Npix=7831/part0.snappy.parquet`, zero download)
- **Sky Cone**: `RA = 245.550 deg`, `Dec = +0.750 deg`, `radius = 0.35 deg` (non-overlapping with `p001`–`p005`; nearest separation `0.875 deg > 0.55 deg`)

## Pre-Registered Selection, Thresholds & Novelty Rules

1. **Sample**: All ZTF DR24 `r`-band (`filterid = 2`) stars inside the cone with strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, and **`15.5 <= r_med <= 18.2`** (focusing on the magnitude sweet spot where ASAS-SN/CSS/Gaia completeness declines while ATLAS Forced Photometry `o`/`c` remains viable).
2. **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars).
3. **Thresholds**:
   - Patch-level Bonferroni: `log10_fap < -(5 + ceil(log10(max(N_patch, 1))))`
   - Cumulative Bonferroni (including `3,620` stars from `p001`–`p005`): `log10_fap < -(5 + ceil(log10(max(3620 + N_patch, 1))))`
4. **Breadth-First Triage & Zero-Prior Screening**:
   - Cheap local screening (`near_alias_2pct`, brighter ZTF neighbour `1.0" < sep <= 5.0"`, local ZTF `g`-band `catflags == 0`).
   - Early external checks: unrestricted live VSX (`60"`, short-circuit if match within `15"`), SIMBAD (`15"`), VizieR targeted variability catalogues, **unrestricted VizieR `5"` all-catalogue inventory** (scanning all table descriptions for variability/period/rotation/eclipsing/pulsating keywords), Gaia DR3 (`I/355/gaiadr3`, `I/352/gedr3dis`, `30"` neighbours), and anonymous PS1 DR2.
