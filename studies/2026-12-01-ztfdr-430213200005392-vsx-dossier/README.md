# Human-Review VSX Submission Dossier: Gaia DR3 `4408556953212027520`

- **Prepared**: `2026-12-01` (UTC)
- **Status**: **Human review draft only — NOT submitted to AAVSO VSX**
- **Candidate State**: `independently_supported` (no claim of `externally_confirmed` or absolute novelty)
- **Prior Classification Notice**: Automated ZTF *g*-band variability classification (`variable` / `Periodic` / `Periodic-other`, `Pvar = 1.000`, no period published) was previously published in **Arévalo et al. (2026, *A&A* 705, A247; `arXiv:2510.06898`, VizieR `J/A+A/705/A247/catalog`)**. This dossier **explicitly cites Arévalo et al. (2026) and does not claim discovery priority**.

## Contents of This Directory

| File | Purpose |
|---|---|
| [vsx-submission-form.md](vsx-submission-form.md) | Field-by-field mapping to AAVSO VSX submission form items (coordinates, identifiers, period, minimum-light HJD epoch, passband ranges, provisional type `BY:` / `ROT`, concise remarks, formal references, original findings vs open uncertainties). |
| [vsx-readiness.md](vsx-readiness.md) | Submission-readiness evaluation against `docs/aavso-vsx-requirements.md` (R01–R12 and P0–P3). |
| [plots/vsx-phase-folded-4band.png](plots/vsx-phase-folded-4band.png) | Original 4-band phase-folded light curves (ZTF DR24 `g`/`r` `catflags == 0` + ATLAS `c`/`o` Task 5424357) on unified HJD time scale, 2 cycles, bright-up, phase 0 = minimum light. |
| [plots/vsx-phase-folded-2021-vs-2p.png](plots/vsx-phase-folded-2021-vs-2p.png) | Seasonal starspot amplitude evolution (2021 high-amplitude vs 2022 collapse) in ZTF `r` + ATLAS `o`, and `2P` folding comparison (`ROT/BY` vs `ELL/EW`). |
| [plots/finding-chart-archival.png](plots/finding-chart-archival.png) | Real archival finding chart: DESI Legacy Surveys DR10 (`3' × 3'`) and Pan-STARRS1 `gri` zoom (`1' × 1'`), N up / E left, showing target isolation and wide-binary companion (`56.1"`). |
| [evidence/vsx-computed-parameters.json](evidence/vsx-computed-parameters.json) | Machine-readable VSX parameter table, HJD time-conversion provenance, and archival image SHA-256 checksums. |
| [reproduce.py](reproduce.py) | Deterministic script to regenerate all plots and `evidence/vsx-computed-parameters.json` from local immutable ZTF HATS and ATLAS Task 5424357 data plus live archival image cutouts. |

## Upstream Studies Referenced (Unmodified)

1. `studies/2026-12-01-hats-exploratory-discovery/` — Initial exploratory discovery (`ZTFDR-430213200005392`).
2. `studies/2026-12-01-ztfdr-430213200005392-catflags0/` — Zero-flag (`catflags == 0`) ZTF DR24 *g*/*r* reanalysis.
3. `studies/2026-12-01-ztfdr-430213200005392-gaia-id/` — Gaia DR3 astrometry, CMD, physical parameters, and neighbour isolation.
4. `studies/2026-12-01-ztfdr-430213200005392-seasonal-stability/` — 9-season phase/amplitude evolution & 5 comparison-star check.
5. `studies/2026-12-01-ztfdr-430213200005392-atlas-validation/` — Pre-registered independent validation via ATLAS Forced Photometry Task `5424357`.
6. `studies/2026-12-01-ztfdr-430213200005392-literature-check/` — Unrestricted live VSX, SIMBAD, VizieR all-catalogue inventory (40 tables), and public literature search.
