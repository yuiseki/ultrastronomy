# Gaia DR3 Astrometric Identification & Physical Characterization Study: `ZTFDR-430213200005392`

- **Date**: 2026-12-01
- **Mode**: **Exploratory / Candidate Identification** (`exploratory: true`), following `docs/aavso-vsx-requirements.md` (R01, R02, R07, R08, R10, Section 5-P0 & P3).
- **Cited baseline studies (untouched)**:
  - `studies/2026-12-01-hats-exploratory-discovery/` (commit `7a2a184aa32a31df26f94cfd553095c80d79a553`)
  - `studies/2026-12-01-ztfdr-430213200005392-catflags0/` (commit `1154933f37a71a631980632c080174b88bc8e39a`)
- **No external submission**: Prepares local evidence only; candidate state remains `unresolved` pending non-ZTF time-series validation.

## 1. Planned Queries and Analyses

1. **Gaia DR3 astrometry & photometry (`evidence/gaia-dr3.json`)**:
   - Query VizieR `I/355/gaiadr3` (via official mirrors `vizier.cfa.harvard.edu` / `vizier.cds.unistra.fr`) within 30 arcseconds of `(244.123474, +0.674405)`.
   - Extract `Source`, `RA_ICRS`, `DE_ICRS` (Epoch 2016.0), `Plx`, `e_Plx`, `PM`, `pmRA`, `pmDE`, `RUWE`, `Gmag`, `BPmag`, `RPmag`, `BP-RP`, `VarFlag`, `NSS`, `IPDfmp`, `E(BP/RP)`, and `Teff`/`logg`/`[Fe/H]`/`Dist`/`AG`/`E(BP-RP)` if available in `I/355/gaiadr3` and `I/355/paramp`.
   - Query Bailer-Jones et al. (2021) geometric/photogeometric distances (`I/352/gedr3dis`, 5 arcsec) to avoid naive $1/\varpi$ inversion bias when parallax S/N is modest.
   - Propagate Gaia DR3 Epoch 2016.0 coordinates linearly via proper motion to Epoch 2000.0 (J2000 for VSX) and Epoch 2021.5 (approximate ZTF DR24 mid-epoch) to check cross-identification with both ZTF g and r positions.
2. **Neighbour & blending assessment (`evidence/neighbours-and-blend.json`)**:
   - Combine Gaia DR3 sources within 30 arcseconds and offline ZTF DR24 Objects HATS (`Norder=4/Dir=0/Npix=1957`, MD5-verified) within 30 arcseconds.
   - Evaluate separations, magnitude differences ($\Delta G$, $\Delta r$), and flux contamination ratios within the indicative survey contamination radii in `docs/aavso-vsx-requirements.md` Section 4.3 (ZTF 2", Gaia 0.7", ATLAS 7", ASAS-SN 17").
   - Check SIMBAD (15 arcsec) via VizieR/CDS or SIMBAD TAP for any existing object identification.
3. **Finding chart & Gaia CMD (`plots/`)**:
   - `plots/finding_chart.svg`: ±35 arcsec field (North up, East left, 10" scale bar) plotting all Gaia DR3 sources, ZTF g/r positions, and 2" / 7" / 17" contamination circles.
   - `plots/gaia_cmd.svg`: Gaia DR3 Colour–Magnitude Diagram ($M_G$ vs $G_{\rm BP}-G_{\rm RP}$) built from a local 15-arcmin field-star sample (`Plx/e_Plx > 10`) overlaid with `ZTFDR-430213200005392` (showing both raw and extinction-corrected positions if `AG`/`E(BP-RP)` exist, with parallax/distance error bars).
4. **Physical hypothesis comparison (`report.md`)**:
   - Evaluate consistency of Gaia astrometry, CMD locus, stellar parameters, and `catflags == 0` ZTF morphology ($P = 0.634616\text{ d}$ / $2P = 1.269232\text{ d}$, amplitude $0.086\text{ mag}$ in r / $0.123\text{ mag}$ in g) against **ROT/BY**, **ELL**, and **EW** hypotheses without forcing a premature classification.
