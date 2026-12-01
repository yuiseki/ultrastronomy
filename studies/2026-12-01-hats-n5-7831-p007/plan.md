# Exploratory Discovery Plan: Patch `hats-n5-7831-p007` (Novelty-First Breadth-First)

- **Date**: `2026-12-01`
- **Mode**: **Exploratory Discovery** (`exploratory: true`, novelty-first breadth-first; running concurrently while ATLAS Task `5424960` processes)
- **Patch ID**: `hats-n5-7831-p007`
- **Data Source**: Local ZTF DR24 HATS Parquet (`Norder=5/Dir=0/Npix=7831/part0.snappy.parquet`, zero download)
- **Sky Cone**: `RA = 244.850 deg`, `Dec = +0.380 deg`, `radius = 0.35 deg` (non-overlapping with `p001`–`p006`; nearest separation `0.666 deg > 0.50 deg`)

## Pre-Registered Selection & Thresholds
1. **Sample**: ZTF DR24 `r`-band (`filterid = 2`), strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `15.5 <= r_med <= 18.2`.
2. **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars).
3. **Thresholds**:
   - Patch-level Bonferroni: `log10_fap < -(5 + ceil(log10(max(N_patch, 1))))`
   - Cumulative Bonferroni (including `4,662` stars from `p001`–`p006`): `log10_fap < -(5 + ceil(log10(max(4662 + N_patch, 1))))`
4. **Early Screening**: Cheap local triage -> unrestricted live VSX (short-circuit), SIMBAD, VizieR targeted + 5" inventory (checking `predInitClass == 'variable'` for Arévalo+ 2026), Gaia DR3, anonymous PS1 DR2.
