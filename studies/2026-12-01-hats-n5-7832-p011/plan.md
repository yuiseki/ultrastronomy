# Exploratory Discovery Plan: Patch `hats-n5-7832-p011`

- **Date**: `2026-12-01`
- **Mode**: **Exploratory Discovery** (`exploratory: true`, novelty-first breadth-first)
- **Patch ID**: `hats-n5-7832-p011`
- **Data Source**: Local ZTF DR24 HATS Parquet (`Norder=5/Dir=0/Npix=7832/part0.snappy.parquet`)
- **Sky Cone**: `RA = 238.000 deg`, `Dec = -1.200 deg`, `radius = 0.45 deg` (non-overlapping with `p001`–`p010`)
- **Selection**: `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `15.5 <= r_med <= 18.2`, `periods2.best_period`.
