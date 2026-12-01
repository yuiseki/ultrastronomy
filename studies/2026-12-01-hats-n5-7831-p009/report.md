# Exploratory Discovery Report: Patch `hats-n5-7831-p009`

- **Study ID**: `2026-12-01-hats-n5-7831-p009`
- **Mode**: Exploratory Discovery (`exploratory: true`, novelty-first breadth-first)
- **Partition & Cone**: Local ZTF DR24 HATS `(5, 0, 7831)`, `RA = 245.900 deg`, `Dec = +1.300 deg`, `radius = 0.25 deg` (non-overlapping with `p001`–`p008`)
- **Quality Filter**: Strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `15.5 <= r_med <= 18.2`
- **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`)
- **Outcome**: **0 surviving uncatalogued candidates** (`2` flagged, `2` rejected as known VSX variables blindly recovered at `log10_fap = -124.8` and `-122.1`)

## Summary
- Eligible searched: **`374`** (`cumulative: 6,629`, `cum_thr: -9.0`).
- Runtime: `277.7 s`.
- Transitioning next to newly downloaded adjacent partition `Norder=5/Dir=0/Npix=7832`.
