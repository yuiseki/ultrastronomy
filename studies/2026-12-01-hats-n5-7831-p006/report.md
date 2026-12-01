# Exploratory Discovery Report: Patch `hats-n5-7831-p006`

- **Study ID**: `2026-12-01-hats-n5-7831-p006`
- **Mode**: Exploratory Discovery (`exploratory: true`, novelty-first breadth-first)
- **Partition & Cone**: Local ZTF DR24 HATS `(5, 0, 7831)`, `RA = 245.550 deg`, `Dec = +0.750 deg`, `radius = 0.35 deg` (non-overlapping with `p001`–`p005`)
- **Quality Filter**: Strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `15.5 <= r_med <= 18.2`
- **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars)
- **Outcome**: **2 zero-prior novelty candidates discovered!** (`3` flagged, `1` rejected as known VSX variable, **`2` surviving `unresolved` candidates with zero prior variability reports across live VSX, SIMBAD, 11 targeted variability catalogues, and VizieR all-catalogue inventory — both classified as `nonvar-star` in Arévalo et al. 2026!**)

---

## 1. Computed Summary

- **Sources in cone**: `7,513` ZTF `r`-band, `1,948` ZTF `g`-band (`catflags == 0`).
- **Eligible `r`-band stars searched**: **`1,042`** (`n >= 100`, `15.5 <= r_med <= 18.2`).
- **Cumulative stars searched across registry**: **`4,662`** (`346` + `771` + `638` + `833` + `1,032` + `1,042`).
- **Thresholds**: Patch `log10_fap < -9.0` (`N = 1,042`), Cumulative `log10_fap < -9.0` (`N = 4,662`).

### Flagged Objects (3 total)

| Priority | Object ID | Gaia DR3 `source_id` | `r_med` | `P_r` (d) | `log10_fap_r` | `g`-band (`P_g`, `log10_fap_g`) | Arévalo+ 2026 | Final State | Prior Literature Status |
|---|---|---|---:|---:|---:|---|---|---|---|
| **#1 (Top)** | **`ZTFDR-430213100003325`** | **`4408609661049194368`** | **16.42** | **0.663738** | **-40.32** | **`0.663738 d` (`-7.94`, exact)** | `nonvar-star` (`0.73`/`0.95`) | `unresolved` | **`not_found_in_searched_catalogues`** |
| #2 | `ZTFDR-482203300018724` | `4408628451528557952` | 17.70 | 0.749818 | -9.64 | `0.749826 d` (`-9.98`, exact) | `nonvar-star` (`0.50`–`0.83`) | `unresolved` | `not_found_in_searched_catalogues` *(caution: near `3/4 d`)* |
| — | `ZTFDR-431216200005755` | — | 16.19 | 7.434939 | -9.18 | `7.44012 d` (`-2.20`) | — | `rejected` | `catalogued` (VSX match within 15") |

---

## 2. Priority Assessment

1. **Rank #1 — `ZTFDR-430213100003325` (`Gaia DR3 4408609661049194368`)**:
   - **Zero prior variability reports**: 0 matches in unrestricted live VSX (`60"`), SIMBAD (`15"`), all 11 classical variability catalogues, and all 36 VizieR tables within `5"` (Arévalo et al. 2026 classified it as `nonvar-star` with `predVarClass = None`).
   - **Strong multi-band coherence**: `r`-band `log10_fap = -40.32` and `g`-band `log10_fap = -7.94` agree to 6 decimal places (`P = 0.663738 d`), far from daily/lunar aliases.
   - **Bright & isolated**: `G = 16.43`, `r = 16.42`, `Plx = 2.228 ± 0.070 mas` (S/N 31.6, `d ≈ 449 pc`), `BP-RP = 1.846`, `Teff ≈ 4169 K` (late-K main-sequence dwarf), `RUWE = 0.941`, and **0 Gaia neighbours within `17.4"`** — ideal for high-S/N ATLAS Forced Photometry and first-slot VSX candidacy.
   - **Action**: Proceed immediately to dedicated deep validation (`studies/2026-12-01-ztfdr-430213100003325-novelty-validation/`).
2. **Rank #2 — `ZTFDR-482203300018724` (`Gaia DR3 4408628451528557952`)**:
   - Also zero prior variability reports (`nonvar-star` in Arévalo+ 2026), with matching `r` and `g` peaks at `P = 0.74982 d` (`log10_fap = -9.64 / -9.98`), `G = 17.67`, `BP-RP = 0.977`, isolated within `24.2"`.
   - Ranked #2 because `P = 0.74982 d` is very close to `3/4 d` (`1.3337 c/d`) and fainter (`r = 17.70`), requiring careful alias/harmonic verification in a subsequent follow-up.
