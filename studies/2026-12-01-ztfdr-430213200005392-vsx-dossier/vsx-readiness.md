# VSX Submission Readiness Evaluation

Evaluated on `2026-12-01` (UTC) against [docs/aavso-vsx-requirements.md](../../docs/aavso-vsx-requirements.md) for **Gaia DR3 `4408556953212027520`** (`ZTFDR-430213200005392`).

- **Overall Technical Readiness**: **READY FOR HUMAN REVIEW** (all automated scientific, astrometric, photometric, independent-survey, plotting, and literature checks completed).
- **Overall Submission Status**: **AWAITING HUMAN DECISION & ACTION** (agents do not submit to VSX, create accounts, or declare external confirmation).

---

## 1. Evaluation Against R01–R12 (`docs/aavso-vsx-requirements.md` §4)

| ID | Requirement | Status | Evidence & Notes |
|---|---|---|---|
| **R01** | Correct identity, Gaia astrometry, subarcsecond J2000 coordinates | **PASS** | Gaia DR3 `4408556953212027520`, J2000 `16 16 29.65 +00 40 27.9` (`244.123523, +0.674412`), PM-propagated (`0.166"`). Confirmed across 2MASS, AllWISE, TIC, PS1, SDSS, ZTF (`gaia-id`, `literature-check`). |
| **R02** | Check unrestricted VSX, SIMBAD, VizieR, and literature | **PASS (with caveat)** | Unrestricted live VSX (60"/180" + 8 aliases): 0 matches. SIMBAD (CfA TAP, 15"/60" + 8 aliases): 0 matches. VizieR all-catalogue inventory (40 tables within 5") **found prior automated classification in Arévalo et al. (2026, *A&A* 705, A247; `Periodic-other`, no period)**, which is explicitly cited with no priority claim. **Caveat**: Authenticated NASA ADS API returned HTTP 401 (no personal token); human may run a quick manual check on `ui.adsabs.harvard.edu`. |
| **R03** | Genuine variability (not instrumental / contamination) | **PASS** | Verified via ZTF `g`/`r` + ATLAS `c`/`o` independent detections, 5 same-quadrant ZTF comparison stars (all constant, forced $A \le 0.008\text{ mag}$), real archival images, and synchronized seasonal spot evolution. |
| **R04** | ZTF photometry strictly `catflags == 0` | **PASS** | Extracted directly from original ZTF DR24 HATS Parquet (`part0.snappy.parquet`, MD5 verified) with `catflags == 0` (`r`: `n=560`, `g`: `n=332`). |
| **R05** | Suitable depth, reliable range, named passband | **PASS** | Representative 2-harmonic extrema computed for `ZG`, `ZR`, `ATLAS c`, `ATLAS o` (both all-time and 2021 high-amplitude ranges), avoiding raw outliers. Target (`16.4–18.3 mag`) is well inside ZTF and ATLAS useful ranges. |
| **R06** | Period, harmonics check, physically appropriate HJD epoch | **PASS** | Weighted `P = 0.634617 ± 0.000003 d`; `P/2` disfavoured, `2P` morphology compared. Unified HJD timestamps (`ZTF HMJD + 2400000.5`; `ATLAS MJD + astropy heliocentric LTT`). Minimum-light epoch `HJD 2459741.027 ± 0.003` matches VSX dark-spot convention. |
| **R07** | Classification with uncertainty flagged when warranted | **PASS** | Proposed **`BY:`** (or `ROT`), supported by CMD (`M_G = 8.57`, `Teff ≈ 3656–3710 K`), colour-dependent amplitude, and seasonal spot evolution. Uncertainty flag `:` retained because spectroscopy is lacking. |
| **R08** | Original phase plots (bright-up, >1 cycle) & archival finding chart | **PASS** | Original 4-band 2-cycle bright-up phase plots (`plots/vsx-phase-folded-4band.png`), seasonal/2P comparison (`plots/vsx-phase-folded-2021-vs-2p.png`), and real Legacy Surveys DR10 + Pan-STARRS1 `gri` finding chart (`plots/finding-chart-archival.png`) generated and visually inspected. |
| **R09** | Survey source IDs & formal references | **PASS** | All aliases, survey IDs, ZTF DR24 DOI (`10.26131/IRSA598`), Masci+ (2019), Tonry+ (2018), Shingles+ (2021), Gaia DR3, El-Badry+ (2021), and Arévalo+ (2026) compiled in [vsx-submission-form.md](vsx-submission-form.md). |
| **R10** | Companion contamination / blending check | **PASS** | Real archival images and Gaia DR3 confirm **0 Gaia neighbours within 25.5"** (nearest `G=20.98` at `25.5"`, wide-binary companion `G=18.71` at `56.1"`). Negligible contamination in both ZTF (`2"`) and ATLAS (`7"`). |
| **R11** | Independent non-ZTF observational support | **PASS** | ATLAS Forced Photometry Task `5424357` independently recovers the exact period blindly in both `o`-band (`n=2826`, `log10 FAP = -74.9`) and `c`-band (`n=651`, `log10 FAP = -18.0`), plus the 2021–2022 amplitude collapse. |
| **R12** | Provenance, locked plan, deterministic recomputation | **PASS** | All upstream studies immutable, executable `reproduce.py` scripts provided, raw data checksummed outside git, `candidates.json` passes `uv run ultra candidates`. |

---

## 2. Candidate-Specific Checklist Status (`docs/aavso-vsx-requirements.md` §5, P0–P3)

| Phase | Items | Status | Reference Study |
|---|---|---|---|
| **P0** | Freeze validation design, Gaia DR3 identity, archival finding chart, unrestricted VSX/SIMBAD/VizieR/literature check | **Complete** | `gaia-id`, `independent-validation`, `literature-check`, `vsx-dossier` |
| **P1** | Zero-flag (`catflags == 0`) ZTF `g`/`r` reanalysis, `P/2` & `2P` test, seasonal stability & 5 comparison stars, representative extrema & period uncertainty | **Complete** | `catflags0`, `seasonal-stability`, `vsx-dossier` |
| **P2** | Independent ATLAS Forced Photometry (`c`/`o`), pre-registered blind recovery, provenance & SHA-256, independent recomputation | **Complete** | `atlas-validation`, `vsx-dossier` |
| **P3 (Technical)** | Classification (`BY:`), HJD minimum-light epoch, compact VSX form table, original phase plots & archival finding chart, formal references | **Complete** | `vsx-dossier` (`vsx-submission-form.md`, `plots/`) |
| **P3 (Human Gate)** | Human researcher inspects plots, verifies current VSX guidelines/FAQ & Arévalo+ (2026) credit convention, optionally runs manual ADS check, and personally decides whether to submit via activated VSX login | **Pending Human** | Required by AAVSO AI policy (S3) and ultrastronomy project policy |

---

## 3. Recommended Pre-Submission Human Checks

Before submitting to AAVSO VSX, the human reviewer should:
1. Visually inspect all three figures in `plots/` and verify agreement with the numbers in [vsx-submission-form.md](vsx-submission-form.md).
2. Confirm on live [vsx.aavso.org](https://vsx.aavso.org/) and [ui.adsabs.harvard.edu](https://ui.adsabs.harvard.edu/) that no new VSX entry or publication has appeared since `2026-12-01T10:52Z`.
3. Choose the primary passband (`ZR` vs `ATLAS o`) and confirm with the live VSX FAQ how to format the `Discoverer` / `References` fields when an object already appears as an unperiodized `Periodic-other` entry in Arévalo et al. (2026, *A&A* 705, A247).
4. Submit personally under the human contributor's own VSX account (respecting the first-time contributor 1-star limit and subsequent 5-stars/week limit).
