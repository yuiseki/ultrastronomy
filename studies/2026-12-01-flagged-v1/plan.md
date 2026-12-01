# Exploratory Validation Study: Ten Uncatalogued Stars Flagged by `ztf-known-periods` (v1)

- **Date**: 2026-12-01
- **Status**: **Exploratory** (`exploratory: true`). The ten stars, their v1 periods, false-alarm probabilities, and epoch counts were already observed in verified records under `contributions/` (`docs/discovery.md`) before this plan was written. Therefore, any `independently_supported` outcome here is exploratory only and cannot substitute for a confirmatory check.
- **No source record modified**: All cited records in `contributions/` remain untouched.

## 1. Input Objects

All ten uncatalogued stars flagged at $\text{FAP} < 10^{-3}$ across the four verified records of `ztf-known-periods` (v1):

| Object ID | Origin record | RA (deg) | Dec (deg) | r_med (mag) | v1 Period (d) | v1 log10 FAP | Epochs |
|---|---|---:|---:|---:|---:|---:|---:|
| `ZTFDR-736206400040315` | `2026-12-01-claude` | 4.102476 | 46.029287 | 20.31 | 0.994669 | -17.617 | 802 |
| `ZTFDR-797216300000746` | `2026-11-23-qoder` | 262.596376 | 57.586996 | 21.06 | 29.537164 | -7.905 | 403 |
| `ZTFDR-796213300010174` | `2026-11-23-qoder` | 262.596163 | 57.586937 | 21.13 | 1.034975 | -7.578 | 679 |
| `ZTFDR-822206100012290` | `2026-12-01-opencode-v1` | 222.683702 | 61.331209 | 21.13 | 29.467468 | -7.204 | 290 |
| `ZTFDR-736206400014262` | `2026-12-01-claude` | 4.098308 | 46.015984 | 20.69 | 29.560691 | -6.997 | 810 |
| `ZTFDR-530201300009245` | `2026-12-01-claude` | 224.317314 | 8.817271 | 19.99 | 0.994551 | -6.537 | 451 |
| `ZTFDR-530201300009293` | `2026-12-01-claude` | 224.319316 | 8.812242 | 20.51 | 0.332413 | -6.216 | 402 |
| `ZTFDR-382206400136116` | `2026-12-01-claude` | 267.911819 | -10.835640 | 19.85 | 0.994531 | -3.874 | 451 |
| `ZTFDR-758211200001071` | `2026-12-01-opencode-v1` | 212.833611 | 49.434139 | 21.12 | 1.035005 | -3.101 | 307 |
| `ZTFDR-382206400157832` | `2026-12-01-claude` | 267.920013 | -10.840919 | 20.38 | 0.368914 | -3.276 | 136 |

Coordinates and median r-band magnitudes were read from the existing verification caches under `.cache/verify/<record>/cones/`. No new data has been fetched prior to writing this plan.

## 2. Checks in Order and State Transition Rules

Every object starts at `flagged` citing its origin record in `contributions/`.

1. **Check 1 — Schedule / lunar alias & v2 re-evaluation (computed on existing r-band data)**:
   - Test whether the v1 frequency $f = 1/P$ lies inside the `periods2` alias mask (within `0.01` cycles/day of an integer, or within `0.005` cycles/day of `n ± 1/29.530589` for integer `n >= 0`), and run `periods2.best_periods` unchanged on the cached r-band light curve.
   - **Rule**: If the v1 frequency lies in the `periods2` mask AND `periods2.best_periods` yields no signal with `log10_fap < -3`, move `flagged -> rejected` with reason `alias_or_schedule`.
   - Otherwise, move `flagged -> candidate` (survives automatic alias check).

2. **Check 2 — Wider catalogue & neighbour cross-match (external)**:
   - Query VSX within 30 arcseconds, VizieR Chen et al. (2020) ZTF Periodic Variable Stars (`J/ApJS/249/18`) within 5 arcseconds, and Gaia DR3 variability summary (`I/358/varisum`) within 5 arcseconds.
   - Also check cached ZTF cone sources within 5 arcseconds for brighter neighbours (`neighbour_or_blend`).
   - **Rule**: A catalogued variable star match within the search radius moves a `candidate` to `rejected` (`catalogued`). A brighter ZTF neighbour within 5 arcseconds moves a `candidate` to `rejected` (`neighbour_or_blend`).

3. **Check 3 — ZTF g-band light curve (same telescope, other filter)**:
   - For every surviving `candidate` (and optionally as diagnostic for rejected stars if budgeted), fetch ZTF g-band light curves from IRSA within 3 arcseconds (`BANDNAME=g`, `BAD_CATFLAGS_MASK=32768`, cut at `until_mjd = 60676.0`).
   - Run `periods2.best_periods` unchanged on the g-band light curve.
   - **Rule**: g-band support requires `n_points >= 50`, `log10_fap < -3`, and `periods.match(P_g, P_r) != "none"` (within 1% of `P_r`, `P_r/2`, or `2*P_r`). Because g-band comes from the same telescope (ZTF), g-band alone cannot promote an object to `independently_supported`; failure to reproduce with `n_points >= 50` is recorded as evidence against reproducibility (`not_reproduced` or `unresolved` depending on depth/amplitude).

4. **Check 4 — Non-ZTF survey check (Gaia DR3 / Pan-STARRS1 DR2)**:
   - Because all ten stars are faint ($r \approx 19.85$ to $21.13$), bright surveys (ASAS-SN, TESS) do not reach them. Query Gaia DR3 (`I/355/gaiadr3` & `I/358/varisum` via VizieR TAP/ASU) and Pan-STARRS1 DR2 detections (via MAST API) at the object coordinates.
   - **Rule**: If a non-ZTF survey provides a light curve with `n_points >= 50` and `periods2.best_periods` recovers the period (`log10_fap < -3` and `periods.match != "none"`), move `candidate -> independently_supported` (marked `exploratory: true`) with the public query URL. If non-ZTF data is available with sufficient epochs and shows no matching period, move to `rejected` (`not_reproduced`). If non-ZTF surveys lack sufficient epochs at this faint magnitude, move to `unresolved` and document the depth limit.

## 3. Outputs

- `studies/2026-12-01-flagged-v1/plan.md` (this file)
- `studies/2026-12-01-flagged-v1/evidence/` (JSON summaries computed by scripts, with source URL, retrieval time, and SHA-256 hash; no raw survey data committed)
- `studies/2026-12-01-flagged-v1/candidates.json` (validated with `uv run ultra candidates`)
- `studies/2026-12-01-flagged-v1/report.md` (Computed / Inferred / Not verified)
