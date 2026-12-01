# Independent ATLAS Forced Photometry Validation: Gaia DR3 `4408609661049194368` (`ZTFDR-430213100003325`)

- **Study ID**: `2026-12-01-ztfdr-430213100003325-atlas-validation`
- **ATLAS Task ID**: `5424960` (`https://fallingstar-data.com/forcedphot/queue/5424960/`)
- **Raw Data Provenance**: `/home/yuiseki/Workspaces/data/ultrastronomy/atlas/job5424960.txt` (stored outside git, `sha256: f1a80abb1fe12fc4...`)
- **Verdict**: **`independently_supported`** (promoted from `unresolved` under pre-registered criteria in [plan.md](plan.md); **first zero-prior `independently_supported` variable-star candidate in `ultrastronomy`**)

## 1. Blind `periods2` Recovery Summary

| Band | Clean `n` | Blind `periods2` `P` (d) | `log10_fap` | Match to ZTF `0.663738 d` | 5-MAD `n` | 5-MAD `P` (d) | 5-MAD `log10_fap` |
|---|---:|---:|---:|---|---:|---:|---:|
| **ATLAS `o`** | 3,323 | `0.662922` | **-20.645** | **exact** (`-0.12%`) | 3,297 | **`0.663713`** | **-28.913** (`-0.0038%`) |
| **ATLAS `c`** | 798 | `0.668060` | **-7.432** | **exact** (`+0.65%`) | 792 | `0.401684` *(1-d alias of P)* | -8.676 |

## 2. Scientific Significance & Next Action

- **Independent 4-band confirmation**: Blindly recovered across ZTF `r` (`-40.3`), ZTF `g` (`-7.9`), ATLAS `o` (`-20.6` / `-28.9` with 5-MAD), and ATLAS `c` (`-7.4`), with zero Gaia DR3 neighbours within `17.4"`.
- **Zero prior variability reports**: Unlike `Gaia DR3 4408556953212027520` (prior ML classification in Arévalo+ 2026), this star has **zero prior variability reports** across live VSX, SIMBAD, VizieR (36 tables; Arévalo+ 2026 classified it as `nonvar-star`), arXiv, OpenAlex, and web search.
- **Human Action Queue**: Promoted to **`HQ-002` (High Priority — #1 First-Slot VSX Submission Review)** in `HUMAN_QUEUE.md`.

## 3. Acknowledgement

This work has made use of data from the Asteroid Terrestrial-impact Last Alert System (ATLAS) project (Tonry et al. 2018; Smith et al. 2020; Shingles et al. 2021).

![ATLAS c/o phase-folded light curves](plots/atlas-phase-folded-co.png)
