# AAVSO VSX Submission Form — Human-Review Draft

> **Important Notice on Priority and Prior Classification**
> Automated variability classification of this star (`OID = 1424_000430_zg_c13_q2`, ZTF *g*-band, `Pvar = 1.000`, `predInitClass = variable`, `predVarClass = Periodic`, `predClass = Periodic-other`, no period published) was previously reported by **Arévalo et al. (2026, *A&A* 705, A247; `arXiv:2510.06898`, VizieR `J/A+A/705/A247/catalog`)**.
> This draft **explicitly credits Arévalo et al. (2026) as prior variability classification and does NOT claim discovery priority**. The human reviewer should verify the current VSX naming/discoverer convention before any submission.

---

## 1. Proposed VSX Form Fields

| VSX Field | Proposed Value | Basis / Verification Notes |
|---|---|---|
| **Primary Name** | `Gaia DR3 4408556953212027520` *(or moderator-preferred catalogue name per VSX FAQ, e.g. `2MASS J16162963+0040278`)* | Gaia DR3 `I/355/gaiadr3`; not yet registered in VSX (`2026-12-01T10:50Z`). |
| **Other Names (Aliases)** | `2MASS J16162963+0040278`<br>`AllWISE J161629.63+004027.8`<br>`TIC 315624336`<br>`PSO J244.1235+00.6744` (`objID 108802441234759712`)<br>`SDSS J161629.64+004027.8` (`objID 1237648675069100678`)<br>`Gaia DR2 4408556953212027520`<br>`ZTFDR-430213200005392` (*r*), `ZTFDR-430113200003532` (*g*)<br>`1424_000430_zg_c13_q2` (Arévalo et al. 2026) | Cross-matched within `< 0.2"` after proper-motion propagation (`studies/2026-12-01-ztfdr-430213200005392-literature-check`). |
| **Coordinates (J2000.0)** | **RA**: `16 16 29.65` (`244.123523 deg`)<br>**Dec**: `+00 40 27.9` (`+0.674412 deg`) | Propagated linearly from Gaia DR3 Epoch 2016.0 (`244.12348458, +0.67438674`) to J2000.0 using Gaia DR3 proper motion (`shift = 0.166"`). |
| **Proper Motion** | `pmRA = -8.71 mas/yr`, `pmDec = -5.67 mas/yr` | Gaia DR3 (`-8.706 ± 0.068`, `-5.671 ± 0.047 mas/yr`). |
| **Constellation** | `Ser` (Serpens Caput) | Confirmed by VizieR `VI/42/out` and nearest VSX neighbour (`OID 5828125`, `Ser`). |
| **Variability Type** | **`BY:`** *(or `ROT`; uncertainty flag `:` recommended)* | Early-M / late-K main-sequence dwarf (`Teff ≈ 3656–3710 K`, `M_G = 8.57`, `BP-RP = 2.209`, `d = 414 pc`) showing coherent `0.6346 d` modulation, monotonic wavelength-dependent amplitude (`g > c > r > o`), and strong 4–7× seasonal amplitude evolution + 0.25-cycle phase drift (starspot evolution). Uncertainty flag `:` reflects lack of spectroscopy to distinguish single active M dwarf from tidally locked `BY`/`RS`-like binary. |
| **Period (d)** | **`0.634617`** *(uncertainty `± 0.000003 d`)* | Inverse-variance weighted mean of independent blind recoveries: ZTF DR24 `r` (`0.634616 ± 0.0000045 d`, `log10 FAP = -47.2`) and ATLAS `o` (`0.634618 ± 0.0000040 d`, `log10 FAP = -74.9`). Also recovered blindly in ZTF `g` (`0.634615 d`) and ATLAS `c` (`0.634645 d`). |
| **Epoch (HJD)** | **`2459741.027`** *(minimum light, `± 0.003 d`)* | Minimum light (faintest magnitude = phase 0.0), following VSX convention for dark-spotted rotational variables (`docs/aavso-vsx-requirements.md` §4.2). Derived from 2-harmonic fit to ATLAS `o` (HJD-corrected) anchored near median epoch; all four bands align in minimum phase within `±0.04` cycles. *Note: rotational phase drifts by ~0.25 cycles across 2018–2025 due to spot migration.* |
| **Magnitude Range & Passband (Primary Choice)** | **Option A (ZTF `r`, `ZR`)**: `16.74 – 16.90 ZR` *(2021 high-amplitude range; all-time mean fit `16.78 – 16.86 ZR`)*<br>**Option B (ATLAS `o`, `o`)**: `16.39 – 16.51 o` *(2021 high-amplitude range; all-time mean fit `16.41 – 16.48 o`)* | Representative 2-harmonic fit extrema (outliers excluded). Human reviewer should pick one primary passband (`ZR` or `o`) for the main VSX fields and note the other bands in Remarks. |
| **Multi-Band Representative Ranges** | - ZTF `g` (`ZG`): `18.18 – 18.28` all-time (`18.15 – 18.32` in 2021, `A = 0.174 mag`)<br>- ATLAS `c`: `17.47 – 17.57` all-time (`17.44 – 17.61` in 2021, `A = 0.167 mag`)<br>- ZTF `r` (`ZR`): `16.78 – 16.86` all-time (`16.74 – 16.90` in 2021, `A = 0.157 mag`)<br>- ATLAS `o`: `16.41 – 16.48` all-time (`16.39 – 16.51` in 2021, `A = 0.117 mag`) | From `evidence/vsx-computed-parameters.json`. |
| **Discoverer / Discovery Reference** | **Do NOT claim personal discovery priority.** Cite **Arévalo et al. (2026)** (`2026A&A...705A.247A`) as prior automated variability classification (no period published), and credit this submission for period determination, multi-band characterization, and independent ATLAS confirmation. | Per user requirement and AAVSO VSX guidelines on prior literature credit. |

---

## 2. Concise VSX Remarks Draft (for Submission Form)

> Previously flagged as a periodic variable (`Periodic-other`, `Pvar = 1.000`, no period published) in the ZTF *g*-band custom photometry catalogue of Arévalo et al. (2026, A&A 705, A247; OID `1424_000430_zg_c13_q2`). Independent period analysis of ZTF DR24 (`catflags == 0`, *r* `n=560`, *g* `n=332`) and ATLAS forced photometry (*o* `n=2796`, *c* `n=648`) yields `P = 0.634617(3) d` with coherent phase across all four bands and monotonically decreasing amplitude toward redder passbands (`0.174` in *g* to `0.117` in *o* during the 2021 high-amplitude season). Both ZTF and ATLAS show synchronized starspot amplitude evolution (high in 2021, collapsing to `~0.03 mag` in 2022, recovering in 2024–2025) and `~0.25`-cycle phase drift. Gaia DR3 places the star on the early-M/late-K main sequence (`G = 16.65`, `BP-RP = 2.21`, `d = 414 pc`, `RUWE = 1.024`); it is the primary of a `23,690 AU` wide binary (`Gaia DR3 4408556884492545408`, 56.1" away; El-Badry et al. 2021). Isolated in Pan-STARRS1 and Legacy Surveys DR10 images (no Gaia neighbour within 25.5").

---

## 3. Formal References

| Role | Citation | Bibcode / DOI / URL |
|---|---|---|
| **Prior automated variability classification** | Arévalo, P., Sánchez-Sáez, P., Sotomayor, B., Lira, P., Bauer, F. E., & Ríos, S. (2026), *A&A*, 705, A247 | `2026A&A...705A.247A` / `arXiv:2510.06898` / VizieR `J/A+A/705/A247/catalog` |
| **ZTF data processing & pipeline** | Masci, F. J., Laher, R. R., Rusholme, B., et al. (2019), *PASP*, 131, 018003 | `2019PASP..131a8003M` |
| **ZTF DR24 dataset** | ZTF Data Release 24 (IRSA / HATS) | DOI: `10.26131/IRSA598` |
| **ATLAS survey** | Tonry, J. L., Denneau, L., Heinze, A. N., et al. (2018), *PASP*, 130, 064505 | `2018PASP..130f4505T` |
| **ATLAS forced photometry server** | Shingles, L., Smith, K. W., Young, D. R., et al. (2021), *Transient Name Server AstroNote*, 7 | `2021TNSAN...7....1S` / Task `5424357` |
| **Gaia DR3** | Gaia Collaboration, Vallenari, A., Brown, A. G. A., et al. (2023), *A&A*, 674, A1 | `2023A&A...674A...1G` |
| **Gaia EDR3 distances** | Bailer-Jones, C. A. L., Rybizki, J., Fouesneau, M., Demleitner, M., & Andrae, R. (2021), *AJ*, 161, 147 | `2021AJ....161..147B` |
| **Wide-binary identification** | El-Badry, K., Rix, H.-W., & Heintz, T. M. (2021), *MNRAS*, 506, 2269 | `2021MNRAS.506.2269E` |
| **Gaia XP stellar parameters** | Huson, S. A., et al. (2025), *ApJ*, 984, 58 | `2025ApJ...984...58H` |
| **Archival imaging (Finding Chart)** | Pan-STARRS1 (Chambers et al. 2016, `arXiv:1612.05560`) & DESI Legacy Imaging Surveys DR10 (Dey et al. 2019, `2019AJ....157..168D`) | Public cutouts (`evidence/vsx-computed-parameters.json`) |

---

## 4. Summary of Original Findings vs Open Uncertainties

### Original Characterization Findings (Beyond Arévalo et al. 2026)
1. **Precision period determination**: `P = 0.634617 ± 0.000003 d` independently recovered blindly in **four passbands across two independent observatories** (ZTF DR24 `r`/`g` with strict `catflags == 0`, and ATLAS Forced Photometry `o`/`c` Task 5424357).
2. **Minimum-light ephemeris on unified HJD**: `HJD 2459741.027 ± 0.003` (minimum light), with all four bands phase-aligned within `±0.04` cycles after proper HMJD/MJD-to-HJD conversion.
3. **Physical evidence favouring starspot rotation (`BY:` / `ROT`) over pure `ELL`/`EW`**:
   - Monotonic colour dependence of amplitude (`g > c > r > o`), consistent with cool dark starspots on an early-M/late-K dwarf (`Teff ≈ 3656–3710 K`, `M_G = 8.57`).
   - Strong, synchronized 4–7× seasonal amplitude evolution (`2021 high -> 2022 collapse -> 2024–2025 recovery`) and ~0.25-cycle phase drift confirmed in both ZTF and ATLAS, while 5 nearby comparison stars remain constant.
   - Folding at `2P = 1.269234 d` shows two symmetric halves without a distinct secondary minimum depth.
4. **Source isolation confirmed on real archival images**: Both DESI Legacy Surveys DR10 and Pan-STARRS1 `gri` cutouts confirm a single isolated red star with zero Gaia DR3 neighbours within `25.5"` (well outside ZTF `2"` and ATLAS `7"` footprints).

### Remaining Uncertainties and Limitations
1. **Single rapid rotator vs active close binary**: Without radial-velocity spectroscopy (Gaia BP/RP low-resolution RV has `e_RV = 204 km/s`, `warning = 8`), an unresolved tidally locked close binary (RS CVn / BY Dra binary) cannot be distinguished from a single active young M dwarf (hence the uncertainty flag `BY:` is recommended).
2. **Phase stability**: Because starspot longitudes evolve by `~0.25` cycles over 8 years, the quoted minimum-light epoch `HJD 2459741.027` is representative of the 2018–2025 mean phase rather than a strictly rigid ephemeris for distant future epochs.
3. **Authenticated NASA ADS full-text search**: Unauthenticated ADS API returned HTTP 401; although live VSX, SIMBAD, VizieR (all 40 tables within 5"), arXiv, OpenAlex, and web searches were checked, full-text ADS search with a personal token remains unexecuted.
4. **No TESS / Gaia epoch photometry**: TESS has 0 observed sectors at this position and Gaia DR3 contains no epoch photometry (`VarFlag = NOT_AVAILABLE`).

---

## 5. Figures Included for Human Review

### 5.1 Four-Band Phase-Folded Light Curves (ZTF DR24 + ATLAS)
![4-band phase-folded light curves](plots/vsx-phase-folded-4band.png)

### 5.2 Seasonal Starspot Evolution (2021 vs 2022) & 2P Comparison
![Seasonal evolution and 2P comparison](plots/vsx-phase-folded-2021-vs-2p.png)

### 5.3 Real Archival Finding Chart (Legacy Surveys DR10 & Pan-STARRS1 gri)
![Archival finding chart](plots/finding-chart-archival.png)
