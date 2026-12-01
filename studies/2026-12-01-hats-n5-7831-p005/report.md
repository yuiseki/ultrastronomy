# Exploratory Discovery Report: Patch `hats-n5-7831-p005`

- **Study ID**: `2026-12-01-hats-n5-7831-p005`
- **Mode**: Exploratory Discovery (`exploratory: true`, novelty-first breadth-first)
- **Partition & Cone**: Local ZTF DR24 HATS `(5, 0, 7831)`, `RA = 244.650 deg`, `Dec = +1.950 deg`, `radius = 0.35 deg` (non-overlapping with `p001`–`p004`)
- **Quality Filter**: Strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `13.5 <= r_med <= 18.0`
- **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars)
- **Outcome**: **0 surviving uncatalogued candidates** (`28` flagged, `28` rejected: `5` known VSX variables blindly recovered and short-circuited + `23` local alias/schedule flags)

---

## 1. Computed Summary

- **Sources in cone**: `10,810` ZTF `r`-band, `1,786` ZTF `g`-band (`catflags == 0`).
- **Eligible `r`-band stars searched**: **`1,032`** (`n >= 100`, `13.5 <= r_med <= 18.0`).
- **Cumulative stars searched across registry**: **`3,620`** (`346` + `771` + `638` + `833` + `1,032`).
- **Thresholds**: Patch `log10_fap < -9.0` (`N = 1,032`), Cumulative `log10_fap < -9.0` (`N = 3,620`).
- **Runtime**: `761.9 s` (`7.9 s` Parquet load, `737.6 s` `periods2`, `16 s` triage + VSX short-circuit).

### Externally Checked Known Variables Recovered (5 of 28 flags; remaining 23 were local aliases)

| Object ID | `r_med` | `P_r` (d) | `log10_fap` | `g`-band match | Matched VSX Entry |
|---|---:|---:|---:|---|---|
| `ZTFDR-482204100004961` | 17.04 | 0.401056 | -91.66 | Yes (`0.401070 d`) | `CSS_J161850.9+021044` |
| `ZTFDR-482204100010673` | 17.57 | 0.353713 | -89.92 | Yes (`0.353708 d`) | `CSS_J161817.0+014309` |
| `ZTFDR-482204100008665` | 17.24 | 0.554842 | -30.23 | Yes (`0.554846 d`) | `Gaia DR3 4408989920277330944` |
| `ZTFDR-482204100003673` | 17.80 | 0.233683 | -21.39 | `3P` (`0.701052 d`) | `Gaia DR3 4409021462517293312` |
| `ZTFDR-482204100016496` | 15.66 | 14.358990 | -17.64 | Near (`14.067 d`) | `ASASSN-V J161927.31+015519.3` |

---

## 2. Inferred Notes

- Brighter variables (`r < 17.8`) in this field are heavily covered by CSS, ASAS-SN, and Gaia DR3 in VSX.
- Proceeding immediately to `hats-n5-7831-p006` (`RA = 245.550, Dec = +0.750, r = 0.35°`), targeting `15.5 <= r_med <= 18.2` where ASAS-SN/CSS/Gaia completeness drops while ATLAS `o`/`c` remains viable.
