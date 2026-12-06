# Gaia DR3 epoch-photometry follow-up plan for p660

## Targets and fixed signals

Use the two coordinate groups in `studies/2026-12-06-hats-n5-363-p660/evidence/discovery-summary.json`:

1. **A, provisional single sky source:** RA 70.11562°, Dec +42.70620°, ZTF period 0.154480 d. The two ZTF DR identifiers `ZTFDR-702215300023357` and `ZTFDR-1742207300014820` are 0.03 arcsec apart and share a g-band series; count them as one target unless independent positional evidence distinguishes them.
2. **B:** RA 70.04070°, Dec +42.62114°, ZTF period 0.161547 d (`ZTFDR-702215300026204`).

This is a targeted, exploratory follow-up: the targets and their ZTF values were selected before this plan.

## Data route and bounded scope

Use the official ESA Gaia Archive DR3 `gaia_source` metadata and its documented DataLink epoch-photometry service, only for the two 5-arcsec cones. First resolve the nearest Gaia DR3 source in each cone, preserving all matches and offsets. Do not treat a Gaia variable-classification flag as independent epoch-photometry support or as a complete novelty search. For each unique match, inspect `has_epoch_photometry`; retrieve an epoch product only when the archive explicitly indicates availability. No sky-wide query, bulk export, or other catalogue search is part of this plan. Do not save raw epoch rows in Git; retain request parameters, retrieval time, status, SHA-256, and derived measurements only.

The primary Gaia DR3 documentation says epoch photometry is served through the Massive Data/DataLink service rather than the main TAP table interface, and is available only for a subset of DR3 sources: <https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html>.

The official Gaia TAP route returned HTTP 503 in an earlier, broader variability-flag cross-check. This plan is a single bounded attempt through the distinct documented DataLink product route. If that route fails or does not return a usable epoch product, stop without repeating the same request and leave the target unresolved.

## Locked analysis and interpretation

- Keep only finite times, finite magnitudes and positive finite uncertainties. Preserve native Gaia G/BP/RP bands and report usable counts, timespan, cadence gaps, and phase coverage at the fixed ZTF period.
- Use the repository's unchanged `periods2.best_period` implementation only when a band has at least 30 usable epochs spanning at least 100 days. Do not tune masks, frequency grids, or thresholds per target. Report its FAP as descriptive under the existing white-noise model, not as calibrated evidence.
- A Gaia period result is *supportive* only if an eligible band independently returns a period within 1% of the fixed ZTF period, has observations in at least four phase quartiles, and the folded amplitude exceeds three times the robust point-to-point scatter. This remains a limited independent consistency check, not sufficient by itself to change a candidate to `independently_supported` because the Gaia sampling and FAP calibration are not established here.
- Missing epochs, insufficient cadence, a Gaia period mismatch, or a failed retrieval do not prove constancy or reject the ZTF signal. Do not alter scientific, novelty, registration, or human-queue states from catalogue metadata alone.
- Novelty remains `insufficiently_checked` until the required VSX, SIMBAD and completed unrestricted VizieR all-catalogue search have each been performed. No ATLAS request is included in this study.

## Reproducibility

Commit this plan before any Gaia query or epoch-data access. A result will cite the immutable p660 record, retain sanitized query metadata and hashes, and keep all four state axes separate. Run all parsing and period calculations over returned epoch data inside the repository's 8 GiB memory / 400% CPU systemd scope.
