# Exploratory Discovery Report: Patch `hats-n5-7831-p002`

- **Study ID**: `2026-12-01-hats-n5-7831-p002`
- **Mode**: Exploratory Discovery (`exploratory: true`, novelty-first breadth-first)
- **Partition & Cone**: Local ZTF DR24 HATS `(5, 0, 7831)`, `RA = 244.800 deg`, `Dec = +1.200 deg`, `radius = 0.20 deg` (non-overlapping with `hats-n5-7831-p001`)
- **Quality Filter**: Strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `13.5 <= r_med <= 19.0`
- **Algorithm**: Frozen `periods2.best_period` (4 parallel CPU workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars)
- **Outcome**: **0 surviving uncatalogued candidates** (null result preserved; 12 flagged, 12 rejected)

---

## 1. Computed Summary

- **Sources in cone**: `4,231` ZTF `r`-band, `2,017` ZTF `g`-band (`catflags == 0`, `>= 20` pts).
- **Eligible `r`-band stars searched**: **`771`** (`n >= 100`, `13.5 <= r_med <= 19.0`).
- **Cumulative stars searched across registry**: **`1,117`** (`346` from `p001` + `771` from `p002`).
- **Thresholds**:
  - Patch-level Bonferroni: `log10_fap < -8.0` (`N = 771`)
  - Cumulative Bonferroni: `log10_fap < -9.0` (`N = 1,117`)
- **Runtime & Efficiency (P4)**:
  - Initial run without thread pinning suffered OpenBLAS thread contention (`4 workers × 36 threads = 144 threads` inside `CPUQuota=400%`).
  - Pinning `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1` reduced 771-star `periods2` execution to `566.7 s` (`0.73 s/star` wall time), with resume from `evidence/checkpoint.json` + VSX short-circuit completing triage in `10.7 s`.

### Flagged Objects (12 total; all rejected)

| Object ID | `r_med` | `n_r` | `P_r` (d) | `log10_fap` | `g`-band match | Triage Outcome | Notes |
|---|---:|---:|---:|---:|---|---|---|
| `ZTFDR-482204400017066` | 15.74 | 661 | 0.334494 | -93.62 | No (`0.250655 d`) | `rejected` (`alias_or_schedule`) | Near 1/3-day alias |
| `ZTFDR-482204400006779` | 18.28 | 657 | 0.140040 | -67.84 | Yes (`0.140040 d`, `-27.5`) | `rejected` (`alias_or_schedule`) | Also known VSX EW `CSS_J161859.4+011214` (`P = 0.280081 d = 2P_r`) |
| `ZTFDR-482204400004700` | 18.52 | 655 | 0.123533 | -66.89 | Yes (`0.123532 d`, `-30.8`) | `rejected` (`alias_or_schedule`) | Also known VSX E `Gaia DR3 4408886836761301760` (`P = 0.247065 d = 2P_r`) |
| `ZTFDR-482204400007563` | 15.79 | 663 | 1.677163 | -51.82 | Yes (`1.677231 d`, `-31.2`) | `rejected` (`catalogued:VSX_live_15`) | Known VSX EA `FASTT 717` (`P = 3.35412 d = 2P_r`, `sep = 0.2"`) |
| `ZTFDR-482204400007712` | 16.96 | 663 | 0.199565 | -15.29 | No (`0.249319 d`) | `rejected` (`alias_or_schedule`) | 5.011 c/d sidereal-day harmonic alias |
| `ZTFDR-482204400005905` | 16.51 | 663 | 0.199570 | -10.79 | No (`0.249312 d`) | `rejected` (`alias_or_schedule`) | 5.011 c/d sidereal-day harmonic alias |
| `ZTFDR-482204400006299` | 17.19 | 662 | 0.199565 | -10.43 | No (`0.249319 d`) | `rejected` (`alias_or_schedule`) | 5.011 c/d sidereal-day harmonic alias |
| `ZTFDR-482204400006489` | 15.71 | 663 | 0.199565 | -9.09 | No (`0.249312 d`) | `rejected` (`alias_or_schedule`) | 5.011 c/d sidereal-day harmonic alias |
| `ZTFDR-482204400006297` | 17.98 | 661 | 0.199565 | -8.98 | No (`0.123395 d`) | `rejected` (`alias_or_schedule`) | 5.011 c/d sidereal-day harmonic alias |
| `ZTFDR-482204400015329` | 18.87 | 636 | 0.142640 | -8.86 | No (`0.249357 d`) | `rejected` (`alias_or_schedule`) | Near 1/7-day alias |
| `ZTFDR-482204400035475` | 18.92 | 613 | 0.199565 | -8.60 | Yes (`0.199565 d`, `-1.8`) | `rejected` (`alias_or_schedule`) | 5.011 c/d sidereal-day harmonic alias |
| `ZTFDR-482204400006041` | 15.90 | 663 | 0.199565 | -8.51 | No (`0.249312 d`) | `rejected` (`alias_or_schedule`) | 5.011 c/d sidereal-day harmonic alias |

---

## 2. Inferred Methodological Lessons (Performance Evaluation)

1. **High blind recall of real variables**: `periods2` cleanly recovered 3 real known VSX eclipsing binaries (`FASTT 717`, `CSS_J161859.4+011214`, `Gaia DR3 4408886836761301760`) at `P/2` with `log10_fap < -51` and exact `g`-band confirmation.
2. **Sidereal-day 5th harmonic (`5.011 c/d`, `P = 0.199565 d`)**: Seven of the 12 flags sit right outside the `±0.01 c/d` integer-day mask of `periods2` (confirming the earlier notebook observation on `5.011 c/d`), and are cleanly caught by `near_alias_2pct` plus lack of strong `g`-band confirmation.
3. **High-harmonic 2% period tolerance trade-off**: At short periods (`1/7 d` and `1/8 d`), a 2% period tolerance (`near_alias_2pct`) spans `±0.14–0.16 c/d` in frequency, which also catches real short-period contact binaries whose `P/2` falls near `1/7` or `1/8 d`. For future algorithm versions (`v3`), a fixed frequency-space sidereal-day mask rather than a fractional period tolerance at high harmonics should be evaluated on a separate version.
4. **Local duplicate ZTF fields**: Separating genuine neighbours (`1.0" < sep <= 5.0"`) from overlapping ZTF field/rcid entries of the same star (`sep <= 1.0"`) prevented false `neighbour_or_blend` rejections.

---

## 3. Not Verified

- No new candidate survived to require Gaia DR3 / ATLAS / VSX follow-up in this patch.
- Next action: advance immediately to the next non-overlapping unexplored patch (`hats-n5-7831-p003`) inside the already-downloaded `Npix=7831` partition.
