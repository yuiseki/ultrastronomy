# Independent ATLAS Forced Photometry Validation: Gaia DR3 `4409349323138564352` (`ZTFDR-430212200004362`)

- **Date (UTC)**: `2026-12-01`
- **ATLAS Task**: `5425223` (`https://fallingstar-data.com/forcedphot/queue/5425223/`, `use_reduced = true`, `mjd_min = 57200.0`)
- **Raw Data Provenance**: `/home/yuiseki/Workspaces/data/ultrastronomy/atlas/job5425223.txt` (`4,096` lines, SHA-256 `07fc380f2eb353af44dac932ca8db23b9d2f27e293d261401a55c91c60ad201d`)
- **Pre-Registered Plan**: `plan.md`
- **Scientific Verdict**: **`independently_supported`**

## 1. Results Summary

| ATLAS Band | Raw Epochs | Clean Epochs (`err==0, S/N>=5, dm<=0.25, chi/N<=10`) | 5-MAD Clipped | Blind `periods2` Period (d) | Blind `log10(FAP)` | 5-MAD Blind Period (d) | 5-MAD `log10(FAP)` | 2-Harmonic Amplitude (mag) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`o`** | 3,274 | 3,128 | 3,084 | **`0.421182`** (`+0.0014%` vs ZTF `0.421176 d`) | **`-17.436`** | **`0.421182`** | **`-35.377`** | `0.0310` (`16.311–16.342`) |
| **`c`** | 820 | 798 | 785 | `0.207028` (no blind match) | `-0.851` | `0.355534` | `-6.118` | `0.0309` (`16.393–16.423`, in-phase with `o`) |

## 2. Assessment Against Pre-Registered Acceptance Rule

- Pre-registered rule: blind `periods2` recovery within `1.0%` of $P = 0.421176\text{ d}$, $2P$, or $P/2$ with $\log_{10}(\text{FAP}) < -5.0$ in at least one ATLAS band.
- ATLAS *o*-band passes decisively both before (`log10(FAP) = -17.436`) and after 5-MAD outlier clipping (`log10(FAP) = -35.377`), recovering $P = 0.421182\text{ d}$ (within `0.0014%` of ZTF).
- ATLAS *c*-band folded at $P$ shows an identical amplitude (`0.0309 mag`) and consistent minimum phase (`HJD 2459787.097` vs `2459787.069` in *o*).
- Target is isolated within `23.3"` in Gaia DR3 (`Teff = 7628 K`, `BP-RP = 0.559`, `RUWE = 0.932`), ruling out neighbour blending.

## 3. Acknowledgements

This work has made use of data from the Asteroid Terrestrial-impact Last Alert System (ATLAS) project (Tonry et al. 2018; Smith et al. 2020; Shingles et al. 2021).
