# Gaia DR3 Identification & Physical Characterization: `ZTFDR-430213200005392`

## Computed

This standalone study identifies the Gaia DR3 counterpart of `ZTFDR-430213200005392` (r-band) / `ZTFDR-430113200003532` (g-band), evaluates neighbours and blending across survey resolutions, places the object on a local Gaia Colour–Magnitude Diagram (CMD), and compares the physical parameters against competing variability hypotheses (`ROT/BY`, `ELL`, `EW`). Earlier studies and records remain untouched.

### 1. Gaia DR3 astrometry, photometry, and physical parameters

| Parameter | Value | Source / Note |
|---|---|---|
| Gaia DR3 `source_id` | `4408556953212027520` | VizieR `I/355/gaiadr3` |
| ICRS position (Epoch 2016.0) | `RA = 244.12348458 deg`, `Dec = +0.67438674 deg` | Gaia DR3 |
| J2000 position (linear PM propagation) | `RA = 244.123523 deg`, `Dec = +0.674412 deg` | Propagated -16.0 yr |
| Parallax $\varpi$ | `2.3674 ± 0.0671 mas` (**S/N = 35.3**) | High reliability |
| Proper motion ($\mu_{\alpha*}, \mu_\delta$) | `(-8.706, -5.671) mas/yr` | Gaia DR3 |
| Astrometric quality / multiplicity | `RUWE = 1.024`, `NSS = 0`, `IPDfmp = 0` | Clean single-star astrometric solution |
| Gaia DR3 photometry | `G = 16.652`, `BP = 17.794`, `RP = 15.585`, `BP - RP = 2.209 mag` | `VarFlag = NOT_AVAILABLE` |
| Bailer-Jones (2021) distance | `rgeo = 419.1 [407.4, 429.2] pc`; `rpgeo = 414.2 [404.7, 423.1] pc` | VizieR `I/352/gedr3dis` (naive $1/\varpi = 422.4\text{ pc}$) |
| Observed absolute magnitude $M_G$ | **`8.57 [8.52, 8.62] mag`** | From `G` and `rpgeo` (no extinction correction) |
| GSP-Phot parameters (model-dependent) | `Teff = 3710 K`, `log g = 4.242`, `[Fe/H] = -0.471`, `AG = 0.504`, `E(BP-RP) = 0.294` | `I/355/gaiadr3` (`Dist_gspphot = 569 pc` disagrees with parallax distance; `I/355/paramp` returned 0 rows) |
| Dereddened CMD position (using GSP-Phot $A_G$) | `M_G,0 = 8.06 mag`, `(BP - RP)_0 = 1.91 mag` | Contingent on GSP-Phot extinction |

### 2. ZTF g/r cross-identification and neighbour / blending audit

- **Same physical object**: The ZTF DR24 r-band (`ZTFDR-430213200005392`) and g-band (`ZTFDR-430113200003532`) reference positions agree to **`0.0021 arcsec`**, and lie **`0.0770 arcsec`** from Gaia DR3 `4408556953212027520` at Epoch 2016.0 (`0.0989 arcsec` at Epoch 2021.5). Both bands unambiguously trace the same physical star.
- **Isolation & blending (Gaia DR3 within 30 arcsec)**:
  - Within ZTF 2" contamination radius: **0 neighbours**
  - Within ATLAS 7" contamination radius: **0 neighbours**
  - Within ASAS-SN 17" contamination radius: **0 neighbours**
  - Nearest Gaia DR3 neighbours (only 2 within 30"):
    1. `4408557155071498880` at **`25.51 arcsec`**, `G = 20.98` ($\Delta G = +4.33$, flux ratio `0.019`)
    2. `4408557159370460288` at **`28.56 arcsec`**, `G = 17.47` ($\Delta G = +0.82$, flux ratio `0.472`)
- Offline ZTF DR24 Objects HATS (`Norder=4/Dir=0/Npix=1957`, 0 network requests) within 30 arcsec confirms the same isolated field.

### 3. Plots and evidence artifacts

- [plots/finding_chart.svg](plots/finding_chart.svg): ±35 arcsec Finding Chart (North up, East left, 10" scale bar) showing all Gaia DR3 sources and ZTF 2" / ATLAS 7" / ASAS-SN 17" circles.
- [plots/gaia_cmd.svg](plots/gaia_cmd.svg): Local Gaia DR3 CMD (106 nearby field stars with $\varpi/\sigma_\varpi > 10$ within 15') overlaid with both observed and GSP-Phot-dereddened positions of `ZTFDR-430213200005392`.
- Evidence files: [evidence/gaia-dr3.json](evidence/gaia-dr3.json), [evidence/astrophysical-params.json](evidence/astrophysical-params.json), [evidence/neighbours-and-blend.json](evidence/neighbours-and-blend.json), [candidates.json](candidates.json) (`uv run ultra candidates`: `ok`, state remains `unresolved`).

## Inferred

### Consistency with competing variability hypotheses (no forced classification)

Combining the Gaia DR3 properties ($M_G \approx 8.06\text{–}8.57$, $BP - RP = 2.21$, $T_{\rm eff} \approx 3710\text{ K}$, early-M / late-K dwarf locus, `RUWE = 1.024`, `NSS = 0`, isolated field) with the `catflags == 0` ZTF morphology ($P = 0.634616\text{ d}$ or $2P = 1.269232\text{ d}$, near-sinusoidal, amplitude `0.086 mag` in r and `0.123 mag` in g, $g - r \approx +1.41$):

| Hypothesis | Period | Supporting evidence | Tension / open questions |
|---|---|---|---|
| **ROT / BY** (spotted rotating K/M dwarf) | $P \approx 0.63462\text{ d}$ | Strongly consistent with early-M/late-K dwarf CMD locus ($M_G \approx 8.1\text{–}8.6$, $T_{\rm eff} \approx 3710\text{ K}$), rapid rotation (~0.63 d), low-amplitude near-sinusoidal waveform, larger amplitude in g than r (cool starspots), and clean single-star astrometry (`RUWE = 1.024`, `NSS = 0`) | Seasonal phase/amplitude evolution (typical of starspots) has not yet been tested; `M_G` lies slightly above the single-star lower MS if GSP-Phot extinction ($A_G \approx 0.50$) is real, which could also indicate youth or an unresolved binary |
| **ELL** (ellipsoidal binary) | $2P \approx 1.26923\text{ d}$ | Photometrically consistent with equal-depth minima at $2P$ (r half-cycle difference `0.0047 mag`) and slightly elevated luminosity if it is a close binary | A detached main-sequence M-dwarf pair at $P_{\rm orb} = 1.27\text{ d}$ typically has small tidal distortion; reaching ~0.09–0.12 mag ellipsoidal amplitude requires either a close/massive companion or an inflated (e.g., pre-main-sequence) component. Radial velocities or spectroscopy are absent |
| **EW** (contact eclipsing binary) | $2P \approx 1.26923\text{ d}$ | Equal-depth sinusoidal modulation at $2P$ can mimic a low-inclination EW light curve | In tension with the dwarf luminosity ($M_G \approx 8.1\text{–}8.6$): main-sequence K/M contact binaries typically have orbital periods of $0.22\text{–}0.45\text{ d}$, whereas filling a Roche lobe at $1.27\text{ d}$ generally requires a significantly larger (evolved or higher-mass) star |

Overall, **ROT/BY** at $P \approx 0.63462\text{ d}$ is the most physically natural explanation given the K/M-dwarf Gaia CMD locus and clean astrometry, while **ELL** at $2P \approx 1.26923\text{ d}$ cannot be excluded from ZTF g/r photometry alone. Classification is intentionally left undecided pending seasonal stability analysis and independent non-ZTF observations.

## Not verified

- **Independent non-ZTF time-series photometry** (ATLAS c/o, ASAS-SN, Gaia epoch photometry): Not queried in this study; because the star has 0 neighbours within 17", ATLAS and ASAS-SN follow-up should be free of bright-neighbour blending.
- **Archival image cutouts (Pan-STARRS1 / DSS)**: The Finding Chart here is constructed from Gaia DR3 catalogued positions rather than pixel-level sky images; faint uncatalogued background galaxies or resolved sub-arcsecond pairs below Gaia's resolution are not visually inspected.
- **SIMBAD / unrestricted live VSX / ATLAS / ASAS-SN variable catalogues**: Not re-queried in this study.
- **GSP-Phot extinction accuracy**: `Dist_gspphot = 569 pc` differs from Bailer-Jones `rpgeo = 414 pc`, so `AG = 0.504` and `Teff = 3710 K` carry model uncertainty; an independent 3D dust map (e.g., Bayestar19) was not queried.
- **Seasonal phase/amplitude drift** in ZTF g/r: Not yet tested.

## Sources & Reproduction

- Gaia Collaboration et al. (2023), Gaia DR3 (`I/355/gaiadr3`, via VizieR CfA/CDS mirrors).
- Bailer-Jones et al. (2021), AJ 161, 147 (`I/352/gedr3dis`, via VizieR).
- ZTF DR24 Objects HATS (`DOI: 10.26131/IRSA598`, partition `Norder=4/Dir=0/Npix=1957`).

To reproduce:

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
  uv run python studies/2026-12-01-ztfdr-430213200005392-gaia-id/reproduce.py
uv run ultra candidates studies/2026-12-01-ztfdr-430213200005392-gaia-id/candidates.json
```
