# Exploratory Discovery Plan: Patch `hats-n5-7831-p004` (Bright-Star Novelty-First)

- **Date**: `2026-12-01`
- **Mode**: **Exploratory Discovery** (`exploratory: true`, novelty-first breadth-first)
- **Patch ID**: `hats-n5-7831-p004`
- **Data Source**: Local ZTF DR24 HATS Parquet (`Norder=5/Dir=0/Npix=7831/part0.snappy.parquet`, zero download)
- **Sky Cone**: `RA = 243.900 deg`, `Dec = +1.550 deg`, `radius = 0.35 deg` (non-overlapping with `p001`, `p002`, `p003`; nearest separation `0.925 deg > 0.50 deg`)

## Pre-Registered Selection, Thresholds & Novelty Rules

1. **Sample**: All ZTF DR24 `r`-band (`filterid = 2`) stars inside the cone with strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, and **`13.5 <= r_med <= 17.8`** (prioritizing brightness suitable for high-S/N independent ATLAS `c`/`o` validation and VSX submission quality).
2. **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars).
3. **Thresholds**:
   - Patch-level Bonferroni: `log10_fap < -(5 + ceil(log10(max(N_patch, 1))))`
   - Cumulative Bonferroni (including `1,755` stars from `p001`–`p003`): `log10_fap < -(5 + ceil(log10(max(1755 + N_patch, 1))))`
4. **Breadth-First Triage & Zero-Prior Screening**:
   - Cheap local checks: `near_alias_2pct`, brighter ZTF neighbour (`1.0" < sep <= 5.0"`), local ZTF `g`-band (`catflags == 0`) period consistency.
   - Early external checks for local survivors: live unrestricted VSX (`60"`, short-circuit if match within `15"`), SIMBAD (`15"`), VizieR targeted variability catalogues, **unrestricted VizieR `5"` all-catalogue inventory** (scanning all returned table descriptions for variability/period/rotation/eclipsing keywords), Gaia DR3 (`I/355/gaiadr3`, `I/352/gedr3dis`, `30"` neighbours), and anonymous PS1 DR2.
   - Any object with zero prior variability/period/classification reports across all queried catalogues and coherent `g`+`r` signal is prioritized for deep verification.
