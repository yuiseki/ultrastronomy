# Exploratory Discovery Report: Patch `hats-n5-7831-p003`

- **Study ID**: `2026-12-01-hats-n5-7831-p003`
- **Mode**: Exploratory Discovery (`exploratory: true`, novelty-first breadth-first)
- **Partition & Cone**: Local ZTF DR24 HATS `(5, 0, 7831)`, `RA = 245.350 deg`, `Dec = +1.650 deg`, `radius = 0.22 deg` (non-overlapping with `p001` and `p002`)
- **Quality Filter**: Strict `catflags == 0`, `hmjd < 61041.0`, `n_points >= 100`, `13.5 <= r_med <= 19.0`
- **Algorithm**: Frozen `periods2.best_period` (4 parallel workers, `OPENBLAS_NUM_THREADS=1`, checkpointed every 50 stars)
- **Outcome**: **0 surviving uncatalogued candidates** (null result preserved; 3 flagged, 3 rejected)

---

## 1. Computed Summary

- **Sources in cone**: `3,731` ZTF `r`-band, `1,502` ZTF `g`-band (`catflags == 0`, `>= 20` pts).
- **Eligible `r`-band stars searched**: **`638`** (`n >= 100`, `13.5 <= r_med <= 19.0`).
- **Cumulative stars searched across registry**: **`1,755`** (`346` + `771` + `638`).
- **Thresholds**:
  - Patch-level Bonferroni: `log10_fap < -8.0` (`N = 638`)
  - Cumulative Bonferroni: `log10_fap < -9.0` (`N = 1,755`)
- **Runtime**: `468.4 s` total (`4.1 s` Parquet load, `461.6 s` `periods2` across 638 stars, `< 3 s` triage + VSX short-circuit).

### Flagged Objects (3 total; all rejected)

| Object ID | `r_med` | `n_r` | `P_r` (d) | `log10_fap` | `g`-band match | Triage Outcome | Notes |
|---|---:|---:|---:|---:|---|---|---|
| `ZTFDR-482203300002924` | 17.50 | 673 | 0.598261 | -95.40 | Yes (`0.598263 d`) | `rejected` (`catalogued`) | Known VSX RRab `CSS_J162136.9+012926` (`P = 0.5982475 d`), caught immediately via VSX short-circuit |
| `ZTFDR-482203300021469` | 16.53 | 671 | 0.496920 | -45.63 | No (`0.987736 d`) | `rejected` (`alias_or_schedule`) | Near 1/2-day alias |
| `ZTFDR-482203300001801` | 15.87 | 672 | 0.166388 | -9.41 | No (`0.482476 d`) | `rejected` (`alias_or_schedule`) | Near 1/6-day alias |

---

## 2. Inferred Performance Assessment

- **False-positive control**: Across `638` stars, only `2` alias flags occurred (both cleanly rejected locally with zero network calls), and the `1` real periodic variable in the cone (`CSS_J162136.9+012926`, RRab) was recovered cleanly in both `r` and `g` and immediately matched to live VSX in `< 1 s`.
- **Cumulative exploration status**: `1,755` eligible stars searched across 3 non-overlapping patches in `Npix=7831` (~`0.35 deg²` of the `3.36 deg²` local partition, leaving >56,000 eligible stars still available offline in this single Parquet file alone).
- **Next step**: Continue breadth-first scanning of additional non-overlapping patches in `Npix=7831` (and subsequent HATS partitions) to identify strictly unreported, high-novelty periodic variable candidates for the first VSX submission slot.
