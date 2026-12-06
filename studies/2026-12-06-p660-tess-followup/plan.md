# Independent TESS follow-up plan for p660 signals

## Objects and frozen ZTF signals

Use coordinate-defined targets from `studies/2026-12-06-hats-n5-363-p660/evidence/discovery-summary.json`:

1. **Target A, one provisional sky source:** RA 70.11562°, Dec +42.70620°, locked ZTF r period 0.15448 d. It has two nearly coincident ZTF DR identifiers (`ZTFDR-702215300023357` and `ZTFDR-1742207300014820`, separation about 0.03 arcsec) sharing the same g-band source and period; treat them as one target, not two discoveries, unless later positional evidence distinguishes them.
2. **Target B:** RA 70.04070°, Dec +42.62114°, locked ZTF r period 0.161547 d (`ZTFDR-702215300026204`).

These two targets were chosen after inspecting the ZTF results. This is a targeted validation study, not a blind evaluation.

## Data and bounded retrieval

Use public TESS observations from MAST solely at these two coordinates, including the coverage metadata needed to identify available sectors and cadence products. Retrieve only a target's matching light-curve product or a small target-pixel cutout if necessary to assess contamination; no bulk sector download. If no suitable TESS product exists, stop for that target and record coverage as unavailable. No ATLAS request is included because all-catalogue novelty screening remains incomplete.

## Locked processing

- Match the nearest TIC/MAST target within 5 arcsec; if no unique match exists, preserve the target as unresolved and do not silently substitute a neighbor.
- Prefer existing SPOC PDCSAP light curves. Keep only finite positive fluxes with `QUALITY == 0`; convert to relative magnitudes with `-2.5 log10(flux/median(flux))`. Do not add per-target detrending, clipping or frequency masks.
- Analyze each sector separately using the repository's unchanged `periods2.best_period` implementation and its existing daily/lunar mask. Require at least 100 good points per sector. Record coverage, cadence, sector, match offset, point count, period, amplitude and FAP; the latter is descriptive under the existing white-noise model and is not treated as empirically calibrated.
- **Independent support criterion:** a target is eligible to transition to `independently_supported` only if at least two separate TESS sectors each have ≥100 good points, recover a best period within 1% of that target's locked ZTF period, and show peak-to-peak relative magnitude variation greater than three times the sector's robust point-to-point scatter. Inspect aperture contamination before applying this criterion. One matching sector, missing data, or an ambiguous TIC association leaves the target `unresolved`; non-recovery is not automatically a scientific rejection.
- This TESS analysis does not establish novelty. Until a complete unrestricted VizieR all-catalogue search and the other required checks finish, novelty remains `insufficiently_checked` and no new ATLAS request is allowed.

## Reproducibility and attribution

Commit this plan before the first MAST coverage query or any TESS product read. Store no raw TESS pixels or light curves in Git. Save only query parameters, retrieval timestamp, service/product identifiers, response hash, processing version and derived measurements, with appropriate NASA/MAST/TESS attribution in the report. Run all downloaded-data parsing and period computations under the repository's required 8 GiB / 400% resource scope.
