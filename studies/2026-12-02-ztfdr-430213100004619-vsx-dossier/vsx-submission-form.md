# AAVSO VSX Submission Form — Human-Review Draft (`HQ-003`, First-Slot Priority #1)

> **Prior-Literature & Novelty Summary**
> Across unrestricted live AAVSO VSX (`60"`/`180"`/`360"` + 6 aliases), SIMBAD (`15"`/`60"` + aliases), a 20-keyword VizieR all-catalogue sweep (`variable`, `variability`, `period`, `rotation`, `rotational`, `flare`, `activity`, `spotted`, `eclipsing`, `binary`, `ZTF`, `ATLAS`, `ASAS`, `CRTS`, `Catalina`, `PTF`, `TESS`, `M dwarf`, `low-mass`, `chromospheric`), 21 targeted variability/rotation catalogues (including Chen+ 2020, Heinze+ 2018, ASAS-SN, Gaia DR3 `varisum`/`vrmod`/`veb`/`vclassre`, CRTS, MEarth, Lu+ 2020), arXiv, OpenAlex, and web search, **no prior variability, period, or rotational classification report was found**. In Arévalo et al. (2026, *A&A* 705, A247; `J/A+A/705/A247/catalog`), the star is explicitly classified as **`nonvar-star`** (`predVarClass = None`). Absence of matches is always conditional on catalogue coverage and unauthenticated NASA ADS API limits (manual ADS check recommended before submission).

---

## 1. Proposed VSX Form Fields

| VSX Field | Proposed Value | Basis / Verification Notes |
|---|---|---|
| **Primary Name** | `Gaia DR3 4408522284236062592` *(or `2MASS J16193558+0042472` per current VSX FAQ preference)* | Gaia DR3 `I/355/gaiadr3`; not registered in live VSX (`2026-12-01T13:47Z`). |
| **Other Names (Aliases)** | `2MASS J16193558+0042472`<br>`AllWISE J161935.56+004246.9`<br>`TIC 326820886`<br>`PSO J244.8982+00.7130` (`objID 108852448982336100`)<br>`Gaia DR2 4408522284236062592`<br>`ZTFDR-430213100004619` (*r*), `ZTFDR-430113100003177` (*g*) | Cross-matched within `< 0.25"` after proper-motion propagation (`evidence/vsx-computed-parameters.json`). |
| **Coordinates (J2000.0)** | **RA**: `16 19 35.58` (`244.898258 deg`)<br>**Dec**: `+00 42 47.0` (`+0.713057 deg`) | Propagated linearly from Gaia DR3 Epoch 2016.0 (`244.89822027, +0.71302919`) using Gaia DR3 proper motion (`0.171"` shift). |
| **Proper Motion** | `pmRA = -8.58 mas/yr`, `pmDec = -6.33 mas/yr` | Gaia DR3 (`-8.584`, `-6.327 mas/yr`). |
| **Constellation** | `Ser` (Serpens Caput) | Confirmed by J2000 coordinates and surrounding VSX entries. |
| **Variability Type** | **`ROT`** *(conservative primary recommendation)* or **`BY:`** *(if specifying late-type dwarf subtype with uncertainty flag)* | See **Section 2** for detailed comparison against official VSX definitions (`about.vartypes`). |
| **Period (d)** | **`6.1819`** (`6.18186 ± 0.00033 d`) | 4-band inverse-variance weighted mean of refined 2-harmonic periods (200× bootstrap + $\Delta\chi^2$ curvature): ZTF *r* `6.18178 ± 0.00052 d` (`log10 FAP = -39.75`), ATLAS *o* `6.18193 ± 0.00051 d` (`-56.49`), ZTF *g* `6.18305 ± 0.00153 d` (`-9.93`), ATLAS *c* `6.18135 ± 0.00104 d` (`-5.67`). ZTF *r* vs ATLAS *o* agree to **`0.00016 d` (`0.22σ`)**. |
| **Epoch (HJD)** | **`2459805.25`** (`2459805.245`, minimum light) | Minimum light (faintest magnitude = phase 0.0), following VSX convention for dark-spotted rotational variables. Unified HJD (`ZTF HMJD + 2400000.5`; `ATLAS MJD + astropy heliocentric LTT`). *Note: spot migration causes ~0.25-cycle phase drift over 10 yr.* |
| **Magnitude Range & Passband (Primary Choice)** | **Option A (ZTF *r*, `ZR`)**: `16.63 – 16.74 ZR` *(2022 peak-activity season; all-time mean fit `16.66 – 16.72 ZR`)*<br>**Option B (ATLAS *o*, `o`)**: `16.16 – 16.25 o` *(2022/2024 high-activity envelope; all-time mean fit `16.20 – 16.24 o`)* | Representative 2-harmonic extrema (raw outliers excluded). Choose one primary passband (`ZR` or `o`) for the main VSX fields and retain multi-band ranges in Remarks. |
| **Multi-Band Representative Ranges** | - ZTF *g* (`ZG`, 472 nm): `18.09 – 18.17` all-time (`A = 0.081 mag`); `18.09 – 18.19` in 2024 (`A = 0.096 mag`)<br>- ATLAS *c* (533 nm): `17.42 – 17.48` all-time (`A = 0.055 mag`); `17.40 – 17.51` in 2024 (`A = 0.105 mag`)<br>- ZTF *r* (`ZR`, 634 nm): `16.66 – 16.72` all-time (`A = 0.064 mag`); `16.63 – 16.74` in 2022 (`A = 0.111 mag`), `16.64 – 16.73` in 2024 (`A = 0.083 mag`)<br>- ATLAS *o* (679 nm): `16.20 – 16.24` all-time (`A = 0.038 mag`); `16.16 – 16.22` in 2022 (`A = 0.066 mag`), `16.19 – 16.25` in 2024 (`A = 0.066 mag`) | From `evidence/vsx-computed-parameters.json`. |

---

## 2. Classification Analysis: `ROT` vs `BY` (Official VSX Definitions)

Per official [VSX Variability Type Designations](https://vsx.aavso.org/vsx/index.php?view=about.vartypes) (verified `2026-12-01`):

- **`BY`**: *"BY Draconis-type variables, which are emission-line dwarfs of dKe-dMe spectral type showing quasi-periodic light changes with periods from a fraction of a day to 120 days and amplitudes from several hundredths to 0.5 mag. in V. The light variability is caused by axial rotation of a star with a variable degree of non-uniformity of the surface brightness (spots) and chromospheric activity."*
- **`ROT`**: *"Spotted stars that weren't classified into a particular class. All the SPOTTED stars in the UNSW list and the very small amplitude spotted stars found by Kepler are included here. Also, some stars that don't fit the current subtypes due to their physical properties have been classified as such."*

### Evidence Comparison for Gaia DR3 `4408522284236062592`

| Criterion | Observation | Supports `ROT` | Supports `BY` |
|---|---|---|---|
| **Spectral Type / Luminosity Class** | Gaia DR3 `Teff = 3547 K`, `BP-RP = 2.494`, `Plx = 2.830 ± 0.057 mas` (`d = 347 pc`, `M_G = 8.67`), TIC v8.2 `Teff = 3444 K`, `R = 0.606 R_sun`, `M = 0.593 M_sun`, `RUWE = 0.997` → **M2–M3 main-sequence dwarf (dM)** | Yes | Yes (dM dwarf) |
| **Period & Morphology** | `P = 6.18186 ± 0.00033 d`, quasi-sinusoidal. `P/2` (`3.091 d`) strongly rejected ($\Delta\text{BIC} = +724$ in ZTF *r*, $+1737$ in ATLAS *o*). `2P` (`12.364 d`) shows identical symmetric minima ($\Delta m_{\min} = 0.004\text{ mag}$ in ZTF *r*, `0.000 mag` in ATLAS *o*; $\Delta\text{BIC} = +23$ to $+27$ favoring `P`), ruling out `EA`/`EB`/`EW` eclipses. | Yes | Yes (`< 120 d`) |
| **Synchronized Spot Evolution (2016–2026)** | ZTF *r* and ATLAS *o* independently track identical seasonal amplitude peaks in 2022 (`0.111` / `0.066 mag`) and 2024 (`0.083` / `0.066 mag`), smooth phase migration (`+0.12 → -0.14 → +0.11` cycles), and synchronized `~0.04 mag` mean-brightness modulation. | Yes (definitive spot signature) | Yes (classic BY Dra behaviour) |
| **Wavelength Dependence** | Amplitude increases toward bluer passbands (`o: 0.038 → r: 0.064 → g: 0.081 mag` all-time; `o: 0.066 → r: 0.083 → g: 0.096 / c: 0.105 mag` in 2024), matching cool dark starspots (`ΔT_spot < 0`). | Yes | Yes |
| **Chromospheric Emission Lines (`dMe`) / Flares** | **No optical spectrum available** to confirm `Hα` or `Ca II H&K` emission lines; no confirmed multi-point flare recorded. | **Preferred** (does not require spectroscopy) | **Requires `:` uncertainty flag (`BY:`)** unless moderator accepts photometric dM classification |

### Recommendation for Human Submitter

- **Recommended Primary Type**: **`ROT`** — strictly satisfies the official VSX vocabulary without assuming unverified spectroscopic emission lines, and is the standard conservative VSX classification for photometrically discovered spotted M dwarfs.
- **Alternative**: **`BY:`** — physically very well motivated (M2–M3 dwarf with classic 6.18 d spot evolution), with the `:` flag transparently denoting lack of spectroscopic emission-line confirmation.

---

## 3. Period, Alias, and Harmonic Verification Summary

| Model / Test | Period (d) | ZTF *r* `chi2_red` | ZTF *r* BIC | ATLAS *o* `chi2_red` | ATLAS *o* BIC | Verdict |
|---|---:|---:|---:|---:|---:|---|
| **`P` (adopted)** | **`6.181860`** | **`2.202`** | **`1222.8`** | **`4.376`** | **`14107.7`** | **Best model in both surveys** |
| `2P` (4-harmonic) | `12.363719` | `2.214` | `1245.8` (`+23.0`) | `4.379` | `14134.3` (`+26.6`) | Symmetric halves ($\Delta m_{\min} \le 0.004\text{ mag}$); penalized by BIC |
| `P/2` (2-harmonic) | `3.090930` | `3.540` | `1946.5` (`+723.7`) | `4.916` | `15844.4` (`+1736.7`) | Strongly rejected (`amp < 0.01 mag`) |
| `1/(1/P + f_sid)` | `0.858737` | `2.701` | `1492.8` (`+270.0`) | `4.827` | `15560.6` (`+1452.8`) | 1-day sideband rejected |
| `1/(1/P - f_sid)` | `1.189097` | `2.806` | `1549.6` (`+326.8`) | `4.729` | `15244.3` (`+1136.6`) | 1-day sideband rejected |
| `1.0 d` / sidereal | `0.997270` | `3.450` | `1898.0` (`+675.2`) | `4.825` | `15552.1` (`+1444.4`) | Window power at `P` is `0.00011` (ZTF) / `0.00008` (ATLAS) |

---

## 4. Concise VSX Remarks Draft (for Submission Form)

> Rotational variable M2–M3 dwarf (`Gaia DR3 4408522284236062592`, `G = 16.39`, `BP-RP = 2.49`, `Plx = 2.83 +/- 0.06 mas`, `d = 347 pc`, `Teff = 3547 K`, `RUWE = 0.997`). Independently recovered blindly in four passbands across ZTF DR24 (`catflags == 0`, *r* `n=546`, *g* `n=337`) and ATLAS forced photometry (*o* `n=3220`, *c* `n=774`), yielding a weighted period `P = 6.18186 +/- 0.00033 d` (ZTF *r* and ATLAS *o* agree to `0.22 sigma`). Both surveys show synchronized 2018–2025 starspot amplitude evolution (peaking at `0.111 mag` in ZTF *r* in 2022 and `0.083 mag` in 2024), smooth `~0.25`-cycle phase migration, `~0.04 mag` mean-brightness variation, and larger amplitudes at bluer wavelengths (`g > r > o`). Five nearby same-field ZTF comparison stars are constant (`forced amp <= 0.0026 mag`). Isolated in Pan-STARRS1 and Legacy Surveys DR10 images (nearest Gaia source `G = 19.81` at `27.1"`). Classified `nonvar-star` in Arévalo et al. (2026); no prior variability report found in VSX, SIMBAD, or VizieR.

---

## 5. Formal References

| Role | Citation | Bibcode / DOI / URL |
|---|---|---|
| **ZTF data processing & pipeline** | Masci, F. J., Laher, R. R., Rusholme, B., et al. (2019), *PASP*, 131, 018003 | `2019PASP..131a8003M` |
| **ZTF DR24 dataset** | ZTF Data Release 24 (IRSA / HATS) | DOI: `10.26131/IRSA598` |
| **ATLAS survey** | Tonry, J. L., Denneau, L., Heinze, A. N., et al. (2018), *PASP*, 130, 064505 | `2018PASP..130f4505T` |
| **ATLAS forced photometry server** | Shingles, L., Smith, K. W., Young, D. R., et al. (2021), *Transient Name Server AstroNote*, 7 | `2021TNSAN...7....1S` / Task `5425086` |
| **Gaia DR3** | Gaia Collaboration, Vallenari, A., Brown, A. G. A., et al. (2023), *A&A*, 674, A1 | `2023A&A...674A...1G` |
| **Gaia EDR3 distances** | Bailer-Jones, C. A. L., Rybizki, J., Fouesneau, M., Demleitner, M., & Andrae, R. (2021), *AJ*, 161, 147 | `2021AJ....161..147B` |
| **TIC v8.2** | Paegert, M., Stassun, K. G., Collins, K. A., et al. (2021), *arXiv:2108.04778* | VizieR `IV/39/tic82` |
| **Archival imaging (Finding Chart)** | Pan-STARRS1 (Chambers et al. 2016, `arXiv:1612.05560`) & DESI Legacy Imaging Surveys DR10 (Dey et al. 2019, `2019AJ....157..168D`) | Public cutouts (`evidence/vsx-computed-parameters.json`) |

---

## 6. Remaining Uncertainties & Pre-Submission Notes

1. **Spectroscopy**: No optical spectrum is available to confirm `Hα`/`Ca II` emission (`dMe`) or radial-velocity binarity; hence `ROT` (or `BY:`) is recommended.
2. **Phase drift**: Spot migration introduces `~0.25`-cycle phase drift across 2016–2026; `HJD 2459805.245` represents the mean 2016–2026 minimum phase, not a rigid long-term ephemeris.
3. **Authenticated NASA ADS search**: Unauthenticated ADS API returned HTTP 401; human reviewer should run a quick manual search on [ui.adsabs.harvard.edu](https://ui.adsabs.harvard.edu/) for `"4408522284236062592" OR "16193558+0042472" OR "326820886"` prior to submission.
4. **Unrestricted blank-keyword VizieR VOTable**: CfA mirror returned HTTP 504 on blank-keyword full VOTable dumps, so full-catalogue coverage was completed via 20 targeted keyword sweeps (`ok = True` for all 20) plus 21 direct variability/rotation catalogue queries (`evidence/vizier-all-catalogue-search.json`).

---

## 7. Figures Included for Human Review

### 7.1 Four-Band Phase-Folded Light Curves (ZTF DR24 + ATLAS)
![4-band phase-folded light curves](plots/vsx-phase-folded-4band.png)

### 7.2 Synchronized Seasonal Spot Evolution, Wavelength Dependence & `2P` Comparison
![Seasonal evolution, wavelength dependence, and 2P comparison](plots/vsx-seasonal-and-wavelength.png)

### 7.3 Real Archival Finding Chart (Legacy Surveys DR10 & Pan-STARRS1 *gri*)
![Archival finding chart](plots/finding-chart-archival.png)
