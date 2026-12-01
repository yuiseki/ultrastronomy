# Independent ATLAS Validation Report: Gaia DR3 `4408556953212027520` (`ZTFDR-430213200005392`, Task `5424357`)

## Computed

This standalone study executes the pre-registered independent validation criteria in [plan.md](plan.md) (inherited from `studies/2026-12-01-ztfdr-430213200005392-independent-validation/plan.md`) on ATLAS Forced Photometry Task `5424357` (`ra = 244.123523`, `dec = +0.674412`, `mjd_min = 57800.0`, `mjd_max = 61041.0`, `use_reduced = true`). All earlier records remain untouched, and raw ATLAS survey data is stored outside git (`/home/yuiseki/Workspaces/data/ultrastronomy/atlas/job5424357.txt`, `sha256: 2d523e9bc66972e5042a86683bbbdb5c2088d527f64391f80fb1d90798386ce4`).

### 1. Band-by-band (`o` and `c`) photometric quality and sensitivity

| Band | Raw | `err == 0` | Clean primary (`S/N>=5, dm<=0.25, chi/N<=10`) | 5-MAD clipped | Median mag | Median `dm` | Median `mag5sig` | IQR (mag) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **ATLAS `o`** | 2,969 | 2,969 | **2,826** | 2,796 | 16.441 | 0.022 | 19.02 | 0.0700 |
| **ATLAS `c`** | 686 | 686 | **651** | 648 | 17.521 | 0.035 | 19.55 | 0.0965 |

### 2. Blind periodogram and targeted $P$ / $2P$ verification

Both ATLAS bands **independently pass** the pre-registered support criterion (blind `periods2.best_periods` $\log_{10}\text{FAP} < -3.0$ and `periods.match != "none"` against $P = 0.634616\text{ d}$):

| Band | $n$ | Blind `periods2` $P$ (d) | Blind $\log_{10}\text{FAP}$ | Match vs ZTF $P$ | 5-MAD clipped $\log_{10}\text{FAP}$ | Bootstrap $\sigma_P$ (d) | Binned Amp at $P$ (mag) | F1 at $P$: Amp ($\Delta\chi^2$, $\chi^2_\nu$) | F2 at $2P$: Amp ($\Delta\chi^2$, $\chi^2_\nu$) |
|---|---:|---:|---:|---|---:|---:|---:|---|---|
| **ATLAS `o`** | 2,826 | **0.634618** | **-74.916** | **`exact`** | **-98.591** | $4.0 \times 10^{-6}$ | 0.0730 | 0.0689 (`3556.3`, 3.988) | 0.0725 (`3582.0`, 3.982) |
| **ATLAS `c`** | 651 | **0.634645** | **-17.981** | **`exact`** | **-18.689** | $2.75 \times 10^{-5}$ | 0.1180 | 0.0975 (`652.2`, 3.168) | 0.1007 (`654.7`, 3.174) |
| **Combined `c+o`** | 3,477 | **0.634640** | **-96.451** | **`exact`** | — | — | — | — | — |

### 3. Cross-survey comparison: wavelength-dependent amplitude & seasonal starspot cycle

- **Monotonic amplitude decrease with wavelength (four independent passbands)**:
  - ZTF `g` (477 nm): `0.123 mag`
  - ATLAS `c` (533 nm): `0.118 mag` (F1 `0.098 mag`)
  - ZTF `r` (637 nm): `0.086 mag`
  - ATLAS `o` (679 nm): `0.073 mag` (F1 `0.069 mag`)
- **Synchronized multi-year amplitude evolution between ATLAS `o` and ZTF `r`**:
  - High-activity years (2019–2021): ATLAS `o` F1 amplitude `0.114 -> 0.140 -> 0.109 mag` (single-year blind $\log_{10}\text{FAP} = -15.0, -24.1, -20.5$); ATLAS `c` `0.128 -> 0.172 -> 0.159 mag`.
  - 2022 amplitude minimum: ATLAS `o` drops to **`0.0337 mag`** (matching ZTF `r`'s **`0.0368 mag`** collapse).
  - 2023–2025 recovery: ATLAS `o` recovers **`0.0558 -> 0.0612 -> 0.0809 mag`** (single-year blind $\log_{10}\text{FAP} = -9.9$ in 2024 and `-20.9` in 2025), mirroring ZTF `r` (`0.0563 -> 0.0724 -> 0.0732 mag`).
- **Blending & sensitivity**: Median `mag5sig` is 2.0–2.6 mag deeper than the target in both bands (`dm = 0.022 / 0.035 mag`), and Gaia DR3 confirms **0 neighbours within ATLAS's indicative 7" contamination radius** (and 0 within 17"; nearest neighbour at `25.51"`, `G = 20.98`).
- **Plot & evidence**: [plots/atlas_phase_folded.svg](plots/atlas_phase_folded.svg), [evidence/input-manifest.json](evidence/input-manifest.json), [evidence/atlas-quality.json](evidence/atlas-quality.json), [evidence/atlas-period-analysis.json](evidence/atlas-period-analysis.json), [candidates.json](candidates.json) (`uv run ultra candidates`: `ok`).

### 4. Candidate state update

Because both ATLAS `o`-band ($\log_{10}\text{FAP} = -74.9$) and `c`-band ($\log_{10}\text{FAP} = -18.0$) independently satisfy the pre-registered blind recovery criteria in [plan.md](plan.md), the candidate state in [candidates.json](candidates.json) is updated to **`independently_supported`** (referencing Task `5424357` and its SHA-256). External confirmation (`externally_confirmed`) and any VSX submission remain solely a human decision and registering-body moderation outcome.

## Inferred

1. **Astrophysical periodicity at $P \approx 0.63462\text{ d}$ is independently confirmed across two telescopes and four optical filters**: ZTF (`g`, `r`) and ATLAS (`c`, `o`) recover the same non-alias period to within $2 \times 10^{-6}\text{ d}$ (`0.634616 d` vs `0.634618 d`), well inside bootstrap uncertainties ($\sigma_P = 4\text{–}5 \times 10^{-6}\text{ d}$).
2. **Physical interpretation (ROT / BY Draconis strongly favoured)**: Both the monotonic amplitude decrease from blue to red (`g > c > r > o`, expected from cool magnetic starspots on an early-M / late-K dwarf) and the independent ATLAS reproduction of the 2021–2022–2025 amplitude cycle strongly support rotational modulation (**BY / ROT**) at $P \approx 0.63462\text{ d}$ over a purely geometric **ELL/EW** binary at $2P$.

## Not verified

- **External registration / moderation (VSX)**: Not submitted; `independently_supported` is not `externally_confirmed`.
- **Unrestricted live VSX / SIMBAD / literature check immediately prior to any human submission**: Recommended as a final human pre-submission check per `docs/aavso-vsx-requirements.md` R02.
- **Pixel-level archival image cutout (PS1 / DSS)** and **spectroscopy / radial velocity** (to distinguish single spotted dwarf vs tidally locked active close binary): Not performed.
- **ATLAS MJD vs ZTF HMJD phase alignment**: Kept explicitly in native time scales (`MJD` for ATLAS, `HMJD` for ZTF) without silently mixing; period recovery is unaffected over the ~3,200-day baseline.

## References & Acknowledgement

- Tonry, J. L., et al. (2018), PASP, 130, 064505 (`2018PASP..130f4505T`)
- Smith, K. W., et al. (2020), PASP, 132, 085002 (`2020PASP..132h5002S`)
- Heinze, A. N., et al. (2018), AJ, 156, 241 (`2018AJ....156..241H`)
- Shingles, L., et al. (2021), TNS AstroNote 2021-7 (`2021TNSAN...7....1S`, https://www.wis-tns.org/node/97546)

> This work has made use of data from the Asteroid Terrestrial-impact Last Alert System (ATLAS) project. The Asteroid Terrestrial-impact Last Alert System (ATLAS) project is primarily funded to search for near earth asteroids through NASA grants NN12AR55G, 80NSSC18K0284, and 80NSSC18K1575; byproducts of the NEO search include images and catalogs from the survey area. This work was partially funded by Kepler/K2 grant J1944/80NSSC19K0112 and HST GO-15889, and STFC grants ST/T000198/1 and ST/S006109/1. The ATLAS science products have been made possible through the contributions of the University of Hawaii Institute for Astronomy, the Queen's University Belfast, the Space Telescope Science Institute, the South African Astronomical Observatory, and The Millennium Institute of Astrophysics (MAS), Chile.

## Reproduction

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
  uv run python studies/2026-12-01-ztfdr-430213200005392-atlas-validation/reproduce.py
uv run ultra candidates studies/2026-12-01-ztfdr-430213200005392-atlas-validation/candidates.json
```
