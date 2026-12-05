# TESS coverage feasibility check: Gaia DR3 `2829307099195717504`

- **Date:** 2026-12-05.
- **Status:** Exploratory archive-coverage check only. The candidate's ZTF period, ATLAS non-recovery, Gaia position and novelty-search status are already recorded in prior studies.
- **Question:** Does MAST/TESSCut list observations covering the propagated Gaia position at a cadence and temporal baseline that could usefully test the recorded `48.764953 d` period?
- **Target:** Gaia DR3 `2829307099195717504`; use the committed J2000 coordinates `(RA, Dec)=(344.67254593°, +17.70355166°)` from `studies/2026-12-05-gaia-2829307099195717504-atlas-validation/plan.md`. Query a single `0.02°` radius.
- **Request scope:** One TESSCut sector-metadata query only. Record endpoint, parameters, UTC time, response status, response byte count, SHA-256, and returned sector identifiers/time coverage. Do not request or download image cutouts or light curves. If the metadata request fails, do not retry in this study.
- **Decision rule:** If no TESS sectors are returned, or available time coverage cannot span at least one target period with useful sampling, stop without fetching photometry. If sector metadata suggests suitable coverage, prepare and commit a separate pre-analysis plan covering source identification, crowding, magnitude, cadence, extraction, and a frozen period-recovery criterion before any TESS flux data are requested or read.
- **Limits:** This is a feasibility check, not an independent validation and not evidence about variability or novelty. It does not change the candidate's scientific-support, novelty, external-registration, or human-queue state. Any non-TESS coverage omitted by the TESSCut footprint result is outside scope.
- **Resource and data handling:** Run the metadata request under the repository's required memory and CPU limits. Save only a compact parsed response and provenance; do not commit large or restricted archive payloads.
