# Exploratory Discovery Plan: Patch `hats-n5-7831-p003`

- **Date**: `2026-12-01`
- **Mode**: **Exploratory Discovery** (`exploratory: true`, novelty-first breadth-first)
- **Patch ID**: `hats-n5-7831-p003`
- **Data Source**: Already-downloaded local ZTF DR24 HATS Parquet (`Norder=5/Dir=0/Npix=7831/part0.snappy.parquet`, zero data download)
- **Sky Cone**: `RA = 245.350 deg`, `Dec = +1.650 deg`, `radius = 0.22 deg` (non-overlapping with `p001` and `p002`; nearest patch separation `0.71 deg > 0.42 deg`)

## Pre-Registered Selection, Thresholds & Priority Rules

1. **Sample**: All ZTF DR24 `r`-band (`filterid = 2`) stars inside the cone with strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, and `13.5 <= r_med <= 19.0`.
2. **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars).
3. **Thresholds**:
   - Patch-level Bonferroni: `log10_fap < -(5 + ceil(log10(max(N_patch, 1))))`
   - Cumulative Bonferroni (including `1,117` stars from `p001` + `p002`): `log10_fap < -(5 + ceil(log10(max(1117 + N_patch, 1))))`
4. **Breadth-First Triage**:
   - Cheap local screening: `near_alias_2pct`, genuine brighter ZTF neighbour (`1.0" < sep <= 5.0"`), and local ZTF `g`-band (`catflags == 0`) period consistency.
   - Early external screening for local survivors: live unrestricted VSX (`60"`, short-circuit if match within `15"`), SIMBAD (`15"`), VizieR targeted variability tables + unrestricted `5"` all-catalogue inventory (catching Arévalo+ 2026 etc.), Gaia DR3 (`I/355/gaiadr3`, `I/352/gedr3dis`, `30"` neighbours), and anonymous PS1 DR2.
   - Rank strictly unreported candidates (`prior_literature_status == not_found_in_searched_catalogues`) by multi-band clarity, isolation, brightness/ATLAS suitability, and physical clarity; queue top candidates in `HUMAN_QUEUE.md` for human-approved ATLAS Forced Photometry without blocking.
