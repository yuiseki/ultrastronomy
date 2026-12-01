# Exploratory Discovery Report: Patch `hats-n5-7831-p004`

- **Study ID**: `2026-12-01-hats-n5-7831-p004`
- **Mode**: Exploratory Discovery (`exploratory: true`, novelty-first breadth-first)
- **Partition & Cone**: Local ZTF DR24 HATS `(5, 0, 7831)`, `RA = 243.900 deg`, `Dec = +1.550 deg`, `radius = 0.35 deg` (non-overlapping with `p001`–`p003`)
- **Quality Filter**: Strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `13.5 <= r_med <= 17.8`
- **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars)
- **Outcome**: **0 zero-prior novelty candidates** (`11` flagged, `10` rejected, `1` `unresolved` with prior automated classification in Arévalo+ 2026 and no `g`-band match — deprioritized for the first VSX slot)

---

## 1. Computed Summary

- **Sources in cone**: `6,474` ZTF `r`-band, `1,702` ZTF `g`-band (`catflags == 0`).
- **Eligible `r`-band stars searched**: **`833`** (`n >= 100`, `13.5 <= r_med <= 17.8`).
- **Cumulative stars searched across registry**: **`2,588`** (`346` + `771` + `638` + `833`).
- **Thresholds**: Patch `log10_fap < -8.0` (`N = 833`), Cumulative `log10_fap < -9.0` (`N = 2,588`).

### Flagged Objects (11 total)

| Object ID | `r_med` | `P_r` (d) | `log10_fap` | `g`-band match | Final State | Prior Literature / Rejection Reason |
|---|---:|---:|---:|---|---|---|
| `ZTFDR-481201400019018` | 17.09 | 0.362759 | -121.53 | Yes (`0.362755 d`) | `rejected` | `catalogued` (VSX `Gaia DR2 4408840043099185920`) |
| `ZTFDR-482204300005823` | 17.06 | 0.362766 | -86.44 | Yes (`0.362755 d`) | `rejected` | `catalogued` (same star as above, duplicate ZTF field) |
| `ZTFDR-482204300004403` | 15.39 | 0.199565 | -18.31 | No | `rejected` | `alias_or_schedule` (5.011 c/d sidereal-day harmonic) |
| `ZTFDR-482204300002267` | 15.48 | 36.421347 | -13.42 | **No** (`1.025 d`) | `unresolved` | `prior_automated_classification:Arevalo+2026` (deprioritized for first VSX slot; scientific record preserved) |
| `ZTFDR-482204200008793` | 16.76 | 0.199560 | -11.77 | Yes (`0.199565 d`) | `rejected` | `alias_or_schedule` (5.011 c/d sidereal-day harmonic) |
| `ZTFDR-482204300003252` | 15.94 | 1.721617 | -11.25 | Yes (`1.721772 d`) | `rejected` | `catalogued` (Heinze et al. 2018 ATLAS `J/AJ/156/241/table4`; not in VSX) |
| `ZTFDR-482204300011337` | 17.39 | 0.199565 | -9.88 | No | `rejected` | `alias_or_schedule` (5.011 c/d sidereal-day harmonic) |
| `ZTFDR-482204300002566` | 16.39 | 0.407032 | -9.17 | Yes (`0.407037 d`) | `rejected` | `catalogued` (VSX `Gaia DR3 4408868802200220800`) |
| `ZTFDR-482204300002575` | 17.44 | 0.199565 | -8.50 | No | `rejected` | `alias_or_schedule` (5.011 c/d sidereal-day harmonic) |
| `ZTFDR-482204400026810` | 16.90 | 0.199565 | -8.40 | No | `rejected` | `alias_or_schedule` (5.011 c/d sidereal-day harmonic) |
| `ZTFDR-482204200009667` | 17.30 | 0.199565 | -8.00 | No | `rejected` | `alias_or_schedule` (5.011 c/d sidereal-day harmonic) |

---

## 2. Inferred Notes

- Early multi-catalogue screening caught both a **non-VSX ATLAS variable** (`ZTFDR-482204300003252` in Heinze+ 2018) and a **prior Arévalo+ (2026) entry** (`ZTFDR-482204300002267`, also lacking `g`-band agreement), avoiding wasted deep follow-up.
- Proceeding immediately to the next non-overlapping patch `hats-n5-7831-p005`.
