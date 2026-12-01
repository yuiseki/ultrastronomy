# VSX Submission Readiness Evaluation (`HQ-003`)

Evaluated on `2026-12-01` (UTC) against [`docs/aavso-vsx-requirements.md`](../../docs/aavso-vsx-requirements.md) for **Gaia DR3 `4408522284236062592`** (`ZTFDR-430213100004619`).

- **Overall Technical Readiness**: **READY FOR HUMAN REVIEW (First-Slot Priority #1)**
- **Overall Submission Status**: **AWAITING HUMAN DECISION & ACTION** (agents do not submit to VSX, create accounts, or declare external confirmation)

---

## 1. Evaluation Against R01–R12 (`docs/aavso-vsx-requirements.md` §4)

| ID | Requirement | Status | Evidence & Notes |
|---|---|---|---|
| **R01** | Correct identity, Gaia astrometry, subarcsecond J2000 coordinates | **PASS** | Gaia DR3 `4408522284236062592`, J2000 `16 19 35.58 +00 42 47.0` (`244.898258, +0.713057`), PM-propagated (`0.171"`). Confirmed across 2MASS, AllWISE, TIC v8.2, PS1, and ZTF. |
| **R02** | Check unrestricted VSX, SIMBAD, VizieR, and literature | **PASS (with ADS API caveat)** | Live VSX (`60"`/`180"`/`360"` + 6 aliases): `0` matches. SIMBAD (`15"`/`60"` + aliases): `0` matches. VizieR 20-keyword all-catalogue sweep + 21 targeted variability/rotation catalogues: `0` prior variability reports (`Arévalo+ 2026` = `nonvar-star`). arXiv, OpenAlex, Web: `0` hits. **Caveat**: Unauthenticated NASA ADS API returned HTTP 401; manual check on `ui.adsabs.harvard.edu` recommended before submission. |
| **R03** | Genuine variability (not instrumental / contamination) | **PASS** | Independent 4-band detections (ZTF `r`/`g` + ATLAS `o`/`c`), 5 same-field ZTF comparison stars (all constant, forced $A \le 0.0026\text{ mag}$), real archival images, and synchronized 2018–2025 seasonal spot evolution across both observatories. |
| **R04** | ZTF photometry strictly `catflags == 0` | **PASS** | Extracted directly from original ZTF DR24 HATS Parquet (`Npix=7831/part0.snappy.parquet`) with `catflags == 0` (*r*: `546/614`, *g*: `337/361`). |
| **R05** | Suitable depth, reliable range, named passband | **PASS** | Representative 2-harmonic extrema computed for `ZG`, `ATLAS c`, `ZR`, `ATLAS o` (all-time and peak seasons), avoiding raw outliers. Target (`16.2–18.2 mag`) lies well inside ZTF and ATLAS useful ranges. |
| **R06** | Period, harmonics/aliases check, physically appropriate HJD epoch | **PASS** | Weighted `P = 6.18186 ± 0.00033 d` (200× bootstrap + $\Delta\chi^2$); `P/2`, `2P`, and 1-day sidereal sidebands quantitatively rejected by BIC and symmetry test. Unified HJD minimum-light epoch `2459805.245` matches VSX dark-spot convention. |
| **R07** | Classification with uncertainty flagged when warranted | **PASS** | Official VSX definitions compared: **`ROT`** recommended as conservative primary type (no spectroscopic emission-line requirement), with **`BY:`** documented as physical dM subtype alternative. |
| **R08** | Original phase plots (bright-up, >1 cycle) & archival finding chart | **PASS** | Original 4-band 2-cycle bright-up phase plot (`plots/vsx-phase-folded-4band.png`), synchronized seasonal/wavelength/`2P` plot (`plots/vsx-seasonal-and-wavelength.png`), and real Legacy DR10 + PS1 *gri* finding chart (`plots/finding-chart-archival.png`) generated and visually inspected. |
| **R09** | Survey source IDs & formal references | **PASS** | All aliases, survey IDs, ZTF DR24 DOI (`10.26131/IRSA598`), Masci+ (2019), Tonry+ (2018), Shingles+ (2021), Gaia DR3, Bailer-Jones+ (2021), and TIC v8.2 compiled in `vsx-submission-form.md`. |
| **R10** | Companion contamination / blending check | **PASS** | Real archival images and Gaia DR3 confirm **0 Gaia neighbours within `27.1"`** (nearest `G = 19.81` at `27.1"`). Negligible contamination in both ZTF (`2"`) and ATLAS (`7"`). |
| **R11** | Independent non-ZTF observational support | **PASS** | ATLAS Forced Photometry Task `5425086` (`sha256=7825e86cadbf3914...`) blindly recovers the exact period in both *o*-band (`n=3220`, `log10 FAP = -56.49`) and *c*-band (`n=774`, `log10 FAP = -5.67`), agreeing with ZTF *r* to `0.22σ`. |
| **R12** | Provenance, locked plan, deterministic recomputation | **PASS** | All upstream studies immutable, executable `reproduce.py` provided, raw data checksummed outside git, `candidates.json` passes `uv run ultra candidates`. |

---

## 2. Candidate-Specific Checklist Status (`docs/aavso-vsx-requirements.md` §5, P0–P3)

| Phase | Items | Status | Reference Study |
|---|---|---|---|
| **P0** | Freeze validation design, Gaia DR3 identity, archival finding chart, unrestricted VSX/SIMBAD/VizieR/literature check | **Complete** | `p007`, `novelty-validation`, `vsx-dossier` |
| **P1** | Zero-flag (`catflags == 0`) ZTF `g`/`r` reanalysis, `P/2`/`P`/`2P` & alias tests, seasonal stability & 5 comparison stars, bootstrap period uncertainty | **Complete** | `novelty-validation`, `vsx-dossier` |
| **P2** | Independent ATLAS Forced Photometry (`c`/`o`), pre-registered blind recovery, provenance & SHA-256, synchronized seasonal verification | **Complete** | `atlas-validation`, `vsx-dossier` |
| **P3 (Technical)** | `ROT` vs `BY` official comparison, HJD minimum-light epoch, compact VSX form table, original plots & archival finding chart, formal references | **Complete** | `vsx-dossier` |
| **P3 (Human Gate)** | Human researcher inspects plots, runs optional manual NASA ADS check, chooses `ROT` vs `BY:` and primary passband (`ZR` vs `o`), and submits personally via activated VSX login | **Pending Human** | Required by AAVSO AI policy (S3) and ultrastronomy policy |
