# Seasonal Stability & Comparison-Star Report: `ZTFDR-430213200005392` (`catflags == 0`)

## Computed

This standalone study analyses the season-by-season stability (2018–2025) of `ZTFDR-430213200005392` (r-band, $n=560$) and `ZTFDR-430113200003532` (g-band, $n=332$) using `catflags == 0` ZTF DR24 HATS photometry (`Norder=5/Dir=0/Npix=7831`, offline, 0 network requests), alongside 5 nearby comparison stars in the exact same ZTF field and CCD quadrant (`fieldid`, `rcid`). All earlier studies and records remain untouched.

### 1. Constancy tests across observing seasons (at $P = 0.634616\text{ d}$)

| Band | Seasons ($n \ge 15$) | Phase $\phi_{\min}$ range [cyc] ($\chi^2/\text{dof}$, $\chi^2_\nu$) | Amplitude $A(P)$ range [mag] ($\chi^2/\text{dof}$, $\chi^2_\nu$) | Mean $c_0$ range [mag] ($\chi^2/\text{dof}$, $\chi^2_\nu$) | Nested Global vs Seasonal F-test ($\Delta\chi^2$, $F$) |
|---|---:|---|---|---|---|
| **r** | 9 | `0.2525` (`196.7/8`, **$\chi^2_\nu = 24.6$**) | `0.023–0.148` (`217.6/8`, **$\chi^2_\nu = 27.2$**) | `0.0346` (`88.6/8`, **$\chi^2_\nu = 11.1$**) | $\Delta\chi^2 = 737.6$, **$F = 17.56$** (dof 24, 512) |
| **g** | 8 | `0.2517` (`69.4/7`, **$\chi^2_\nu = 9.92$**) | `0.024–0.166` (`35.2/7`, **$\chi^2_\nu = 5.03$**) | `0.0259` (`8.7/7`, $\chi^2_\nu = 1.24$) | $\Delta\chi^2 = 152.6$, **$F = 4.10$** (dof 21, 307) |

### 2. Season-by-season evolution (r-band and g-band, `catflags == 0`)

| Year | r: $n$ | r: $c_0$ (mag) | r: $A(P)$ (mag) | r: $\phi_{\min}(P)$ (cyc) | r: $A_1/A_2$ ($2P$) | r: blind `periods2` | g: $n$ | g: $A(P)$ (mag) | g: $\phi_{\min}(P)$ (cyc) |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| 2018 | 23 | 16.8275 ± 0.0045 | 0.0705 ± 0.0127 | -0.1669 ± 0.0283 | 0.39 | — ($n<50$) | 27 | 0.1230 ± 0.0287 | -0.1349 ± 0.0342 |
| 2019a | 20 | 16.8227 ± 0.0098 | 0.0230 ± 0.0203 | +0.0856 ± 0.2997 | 2.19 | — ($n<50$) | — | — | — |
| 2019b | 48 | 16.8252 ± 0.0034 | 0.1194 ± 0.0096 | -0.0566 ± 0.0125 | 0.04 | — ($n<50$) | 32 | 0.1167 ± 0.0195 | -0.0985 ± 0.0270 |
| 2020 | 39 | 16.8235 ± 0.0035 | 0.1393 ± 0.0091 | -0.0380 ± 0.0106 | 0.09 | — ($n<50$) | 28 | 0.1105 ± 0.0325 | -0.0201 ± 0.0415 |
| **2021** | **96** | **16.8102 ± 0.0023** | **0.1480 ± 0.0066** | **+0.0580 ± 0.0073** | 0.07 | **0.63442 d (-12.16)** | **55** | **0.1656 ± 0.0150** | **+0.0786 ± 0.0150** |
| **2022** | **92** | **16.8263 ± 0.0025** | **0.0368 ± 0.0065** | +0.0230 ± 0.0307 | 0.07 | 0.63509 d (-1.95) | **47** | **0.0243 ± 0.0235** | +0.1168 ± 0.1753 |
| **2023** | **92** | **16.8143 ± 0.0032** | **0.0563 ± 0.0091** | **-0.1062 ± 0.0262** | 0.29 | **0.31744 d (-3.73)** | **44** | **0.0392 ± 0.0256** | **-0.0814 ± 0.0885** |
| 2024 | 76 | 16.8119 ± 0.0029 | 0.0724 ± 0.0078 | -0.1247 ± 0.0184 | 0.16 | **0.63464 d (-5.37)** | 50 | 0.1053 ± 0.0173 | -0.0862 ± 0.0270 |
| 2025 | 53 | 16.8448 ± 0.0036 | 0.0732 ± 0.0100 | -0.0572 ± 0.0217 | 0.12 | 0.38778 d (-2.87) | 48 | 0.1180 ± 0.0214 | -0.0407 ± 0.0275 |

### 3. Same-quadrant comparison stars (`fieldid=430`, same `rcid`, within 85")

| Comparison Star | Sep | $r_{\rm med}$ | $n$ (`catflags==0`) | IQR (mag) | Forced $A(P)$ (mag) | Blind `periods2` $\log_{10}\text{FAP}$ | Seasonal $c_0$ range (mag) | Corr with target $c_0$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `ZTFDR-430213200005304` | 28.7" | 17.423 | 558 | 0.0325 | 0.0080 ± 0.0035 | -0.613 | 0.0092 | +0.346 |
| `ZTFDR-430213200005374` | 34.1" | 16.514 | 560 | 0.0228 | 0.0045 ± 0.0024 | -0.052 | 0.0118 | -0.114 |
| `ZTFDR-430213200005288` | 57.2" | 16.440 | 560 | 0.0237 | 0.0008 ± 0.0024 | -0.890 | 0.0116 | -0.024 |
| `ZTFDR-430213200005619` | 68.2" | 17.134 | 560 | 0.0282 | 0.0068 ± 0.0030 | -0.035 | 0.0092 | +0.279 |
| `ZTFDR-430213200005604` | 84.2" | 17.064 | 559 | 0.0268 | 0.0032 ± 0.0030 | 0.000 | 0.0112 | -0.236 |

- **Plots**: [plots/seasonal_phase_p.svg](plots/seasonal_phase_p.svg), [plots/seasonal_phase_2p.svg](plots/seasonal_phase_2p.svg), [plots/seasonal_trends.svg](plots/seasonal_trends.svg).
- **Evidence**: [evidence/seasonal-stability.json](evidence/seasonal-stability.json), [evidence/comparison-stars.json](evidence/comparison-stars.json), [candidates.json](candidates.json) (`uv run ultra candidates`: `ok`, state remains `unresolved`).

## Inferred

1. **Common photometric systematics are ruled out**: All 5 nearby comparison stars on the same ZTF CCD quadrant show no periodicity at $P = 0.6346\text{ d}$ (forced $A(P) \le 0.008\text{ mag}$, blind $\log_{10}\text{FAP} \ge -0.89$) and seasonal mean-magnitude drifts of only `0.009–0.012 mag` with weak/mixed correlation (`-0.24` to `+0.35`) against the target (`0.035 mag`).
2. **Highly significant, g/r-synchronized amplitude evolution, phase drift, and waveform change**:
   - Peak-to-peak amplitude at $P$ drops by a factor of ~4–7 between 2021 (`r = 0.148`, `g = 0.166 mag`) and 2022 (`r = 0.037`, `g = 0.024 mag`), then recovers in 2024–2025 (`r = 0.073`, `g = 0.118 mag`).
   - Phase of minimum drifts smoothly in both bands together from `-0.17 / -0.13` (2018) to `+0.06 / +0.08` (2021), then shifts by ~0.18 cycles after the 2022 amplitude minimum to `-0.12 / -0.09` (2023–2024).
   - In 2023, the blind r-band periodogram peaks at **$P/2 = 0.31744\text{ d}$** ($\log_{10}\text{FAP} = -3.73$), characteristic of a double-dip waveform when active starspot longitudes appear on opposite hemispheres.
3. **Implications for ROT/BY vs ELL vs EW**:
   - **ROT / BY Draconis ($P \approx 0.6346\text{ d}$)**: Strongly favoured. Synchronized g/r amplitude collapse and recovery, 0.25-cycle phase drift, transient $P/2$ double-wave morphology in 2023, and long-term mean-brightness changes are textbook signatures of evolving starspots on a rapidly rotating early-M / late-K dwarf (`Gaia DR3 4408556953212027520`, $T_{\rm eff} \approx 3710\text{ K}$). This also explains why sparse Pan-STARRS1 DR2 epochs from 2010–2014 showed excess scatter without blind phase coherence.
   - **Pure ELL / EW ($2P \approx 1.2692\text{ d}$)**: Strongly disfavoured as the sole mechanism. Pure geometric orbital modulation cannot produce a 4x–7x amplitude collapse (2021 -> 2022) or a 0.25-cycle phase shift in a fixed-ephemeris binary.
4. **What remains indistinguishable from ZTF photometry alone**:
   - Whether the star is a **single spotted M/K dwarf (BY/ROT)** or a **tidally locked active close binary (e.g., BY + weak ELL or RS CVn-like system)** cannot be separated without radial velocities or spectroscopy. A low-amplitude geometric ellipsoidal floor ($\lesssim 0.02\text{–}0.03\text{ mag}$) during the 2022 minimum-activity season cannot be ruled out by ZTF photometry alone.

## Not verified

- **Independent non-ZTF time-series confirmation** (e.g., ATLAS Forced Photometry): Still required before promoting the candidate beyond `unresolved`.
- **Spectroscopy / radial velocities / H$\alpha$ or X-ray activity indicators**: Not checked.
- **g-band comparison stars**: Only r-band comparison stars on the same quadrant were audited; g-band seasonal stability mirrors r-band closely, arguing against a g-only instrumental effect.

## Reproduction

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
  uv run python studies/2026-12-01-ztfdr-430213200005392-seasonal-stability/reproduce.py
uv run ultra candidates studies/2026-12-01-ztfdr-430213200005392-seasonal-stability/candidates.json
```
