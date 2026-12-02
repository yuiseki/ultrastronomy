# AAVSO VSX Submission Dossier: Gaia DR3 `4408522284236062592` (`ZTFDR-430213100004619`, `HQ-003`)

This directory contains the complete human-review AAVSO VSX first-slot submission dossier for **Gaia DR3 `4408522284236062592`** (`ZTFDR-430213100004619` / `2MASS J16193558+0042472` / `TIC 326820886`), designated **`HQ-003`** in [`HUMAN_QUEUE.md`](../../HUMAN_QUEUE.md).

- **Prepared (UTC)**: `2026-12-01` (`2026-12-02` JST)
- **Scientific State**: `independently_supported` (ZTF DR24 `catflags == 0` *r*/*g* + ATLAS Forced Photometry Task `5425086` *o*/*c*, 4-band blind recovery within `0.22σ`)
- **Prior-Literature Status**: `not_found_in_searched_catalogues` (0 prior variability/period/rotation/classification reports across unrestricted live VSX, SIMBAD, 20-keyword VizieR all-catalogue sweep, 21 targeted variability/rotation catalogues, Arévalo+ 2026=`nonvar-star`, arXiv, OpenAlex, and web search)
- **External Submission Status**: Submitted to VSX by a person at 2026-12-01 23:08 UTC, `revid=853640`, awaiting moderation. The dossier below is as prepared before submission; what was actually entered is not recorded here. See `HUMAN_QUEUE.md` (HQ-003).

## Contents

| File | Purpose |
|---|---|
| [`vsx-submission-form.md`](vsx-submission-form.md) | Complete VSX form field mapping, concise Remarks draft, `ROT` vs `BY` official-definition comparison, formal references, original findings, and open uncertainties |
| [`vsx-readiness.md`](vsx-readiness.md) | Compliance evaluation against `docs/aavso-vsx-requirements.md` (`R01`–`R12`, `P0`–`P3`) |
| [`reproduce.py`](reproduce.py) | Deterministic script regenerating all 4-band period uncertainties, alias/harmonic tests, synchronized seasonal evolution, wavelength dependence, and figures |
| [`evidence/vsx-computed-parameters.json`](evidence/vsx-computed-parameters.json) | Full machine-readable verification parameters, bootstrap uncertainties, BIC comparisons, seasonal tables, and cutout SHA-256 hashes |
| [`evidence/vizier-all-catalogue-search.json`](evidence/vizier-all-catalogue-search.json) | Complete 20-keyword VizieR all-catalogue sweep and 21 targeted variability/rotation catalogue verification log |
| [`plots/vsx-phase-folded-4band.png`](plots/vsx-phase-folded-4band.png) | 4-band (ZTF *g*, ATLAS *c*, ZTF *r*, ATLAS *o*) 2-cycle bright-up phase-folded light curves |
| [`plots/vsx-seasonal-and-wavelength.png`](plots/vsx-seasonal-and-wavelength.png) | Synchronized 2016–2026 ZTF *r* / ATLAS *o* seasonal spot evolution, wavelength-dependent amplitude profile, and `2P` comparison |
| [`plots/finding-chart-archival.png`](plots/finding-chart-archival.png) | Real archival finding chart (DESI Legacy Surveys DR10 `3'×3'` and Pan-STARRS1 *gri* `1'×1'`) |

## Upstream Immutable Studies

- Discovery patch: `studies/2026-12-01-hats-n5-7831-p007/`
- Deep novelty & comparison-star validation: `studies/2026-12-01-ztfdr-430213100004619-novelty-validation/`
- Pre-registered independent ATLAS validation (Task `5425086`): `studies/2026-12-01-ztfdr-430213100004619-atlas-validation/`
