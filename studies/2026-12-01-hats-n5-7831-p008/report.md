# Exploratory Discovery Report: Patch `hats-n5-7831-p008`

- **Study ID**: `2026-12-01-hats-n5-7831-p008`
- **Mode**: Exploratory Discovery (`exploratory: true`, novelty-first breadth-first; executed concurrently while ATLAS Task `5424960` processed)
- **Partition & Cone**: Local ZTF DR24 HATS `(5, 0, 7831)`, `RA = 243.600 deg`, `Dec = +1.000 deg`, `radius = 0.25 deg` (non-overlapping with `p001`–`p007`)
- **Quality Filter**: Strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `15.5 <= r_med <= 18.2`
- **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars)
- **Outcome**: **0 surviving uncatalogued candidates** (`3` flagged, `3` rejected: 1 known VSX variable recovered across 2 overlapping ZTF fields + 1 local alias)

---

## 1. Computed Summary

- **Sources in cone**: `5,304` ZTF `r`-band, `1,421` ZTF `g`-band (`catflags == 0`).
- **Eligible `r`-band stars searched**: **`721`** (`n >= 100`, `15.5 <= r_med <= 18.2`).
- **Cumulative stars searched across registry**: **`6,255`** (`p001`–`p008`).
- **Thresholds**: Patch `log10_fap < -8.0` (`N = 721`), Cumulative `log10_fap < -9.0` (`N = 6,255`).
- **Runtime**: `587.7 s` (`6.5 s` Parquet load, `577.0 s` `periods2`, `< 5 s` triage + VSX short-circuit).
