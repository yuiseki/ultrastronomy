# Exploratory Discovery Report: Patch `hats-n5-7831-p007`

- **Study ID**: `2026-12-01-hats-n5-7831-p007`
- **Mode**: Exploratory Discovery (`exploratory: true`, novelty-first breadth-first; executed concurrently while ATLAS Task `5424960` processed)
- **Partition & Cone**: Local ZTF DR24 HATS `(5, 0, 7831)`, `RA = 244.850 deg`, `Dec = +0.380 deg`, `radius = 0.35 deg` (non-overlapping with `p001`–`p006`)
- **Quality Filter**: Strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `15.5 <= r_med <= 18.2`
- **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars)
- **Outcome**: **1 high-priority zero-prior candidate discovered!** (`27` flagged, `26` rejected [4 known VSX variables blindly recovered + 22 local aliases], **`1` surviving `unresolved` candidate: `Gaia DR3 4408522284236062592` / `ZTFDR-430213100004619`**)

---

## 1. Computed Summary

- **Sources in cone**: `8,175` ZTF `r`-band, `1,642` ZTF `g`-band (`catflags == 0`).
- **Eligible `r`-band stars searched**: **`872`** (`n >= 100`, `15.5 <= r_med <= 18.2`).
- **Cumulative stars searched across registry**: **`5,534`** (`p001`–`p007`).
- **Thresholds**: Patch `log10_fap < -8.0` (`N = 872`), Cumulative `log10_fap < -9.0` (`N = 5,534`).

### Externally Checked Objects (5 of 27 flags; remaining 22 were local aliases)

| Object ID | Gaia DR3 `source_id` | `r_med` | `P_r` (d) | `log10_fap_r` | `g`-band (`P_g`, `log10_fap_g`) | Final State | Notes |
|---|---|---:|---:|---:|---|---|---|
| **`ZTFDR-430213100004619`** | **`4408522284236062592`** | **16.69** | **6.180168** | **-39.75** | **`6.183755 d` (`-9.93`, exact)** | **`unresolved`** | **0 matches in live VSX, SIMBAD, 11 targeted variability catalogues; Arévalo+ 2026 = `nonvar-star` (`0.873`). M2–M3 dwarf (`Teff=3547 K`, `Plx=2.83 mas` [S/N 49.5], `G=16.39`, `RUWE=0.997`), isolated within `27.1"`. *(VizieR 5" inventory timed out during batch run; must be verified before treating as fully zero-prior.)*** |
| `ZTFDR-430213100008220` | — | 15.78 | 0.456634 | -87.44 | `0.456633 d` (`-49.23`) | `rejected` | `catalogued` (VSX match within 15") |
| `ZTFDR-430213100006519` | — | 17.58 | 0.121267 | -85.91 | `0.121267 d` (`-42.45`) | `rejected` | `catalogued` (VSX match within 15") |
| `ZTFDR-430213100008075` | — | 16.09 | 0.409894 | -37.09 | `0.409899 d` (`-16.52`) | `rejected` | `catalogued` (VSX match within 15") |
| `ZTFDR-430213100006295` | — | 16.32 | 0.578279 | -10.71 | `3.663065 d` (`-3.84`) | `rejected` | `catalogued` (VSX match within 15") |

---

## 2. Next Steps

1. Re-run the VizieR `5"` all-catalogue inventory for `Gaia DR3 4408522284236062592` (`ZTFDR-430213100004619`) to confirm complete absence of prior variability reports.
2. Continue polling ATLAS Task `5424960` (`Gaia DR3 4408609661049194368`); once finished, download and run pre-registered independent validation.
