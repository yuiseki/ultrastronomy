# p663 candidate ZTFDR-702215300007420: bounded TESS follow-up

## Question and scope

This study tests whether TESS FFI photometry independently recovers the fixed p663 ZTF DR24 period of 4.430529 d, and whether fixed-frequency pixel amplitudes localize to Gaia DR3 204707384100581888 rather than the nearby VSX type-E source Gaia DR3 204707452820081408. It tests signal support only. The p663 unrestricted VizieR search is incomplete, so novelty remains `insufficiently_checked`; no unknown-object claim or ATLAS request is made.

The plan and scripts were committed as `bec9528` before the Gaia/TESS requests. Only the preselected earliest and latest available TESS sectors were retrieved (19 and 86); raw ZIP cutouts remain outside Git. Gaia metadata attribution: ESA/Gaia DPAC, Gaia DR3, CC BY-NC 3.0 IGO.

## Results

- Gaia TAP query: HTTP 200, 50 response rows; the evidence retains only the two preselected Gaia sources and fields used here, alongside the response hash. The nearest source was Gaia DR3 204707384100581888, consistent with the p663 counterpart. The query also returned Gaia DR3 204707452820081408 at RA=69.8072651°, Dec=+43.1729967°, with `phot_variable_flag=VARIABLE`, matching the VSX neighbour identified during p663 triage.
- TESSCut sector availability: HTTP 200, three sectors available. The plan selected sectors 19 and 86. Both 11×11-pixel cutouts were retrieved successfully and saved outside the repository (SHA-256 values are in `evidence/retrieval.json`).
- Sector 19: 1,124 valid positive-aperture cadences over 25.04 d; `periods2.best_period` returned 15.811477 d (`log10 FAP=-49.217`), not within 1% of 4.430529 d, its half or double. Fixed-frequency centroid offset from target was 0.624 px, but central-5×5/outer median amplitude ratio was 1.004, below the pre-set 2.0 threshold. The centroid was 1.948 px from the VSX neighbour's predicted pixel position, so it was 1.324 px closer to the target and passed the 0.5 px separation criterion.
- Sector 86: 7,378 valid positive-aperture cadences over 26.56 d; the best period was 13.746734 d (`log10 FAP=-300`, the implementation's floor), also outside the pre-set period match. The centroid offset from target was 0.255 px, but the central/outer ratio was 1.002, again below threshold. The centroid was 2.134 px from the neighbour position, 1.879 px closer to the target, passing that separation criterion.
- Because both sectors failed the period screen, the single preregistered fixed-phase sensitivity injection was run. The HATS r-band fixed-period semi-amplitude from 897 `catflags == 0` measurements was 0.009499 mag. `periods2` returned the same nonmatching best periods in both injected sectors; neither recovered within 1%. This one-phase, undiluted injection is a sensitivity check, not evidence of a TESS detection. Failure is inconclusive and does not establish that the true signal is absent.

## Interpretation

This TESS attempt does not independently support the ZTF period under the frozen criteria. The strong low-frequency TESS best periods and nearly uniform fixed-frequency pixel amplitude maps also fail the planned localization criteria. The pixel centroids were closer to the target than to the VSX neighbour, but the broad central-to-outer amplitude ratios failed. Given the unsuccessful single-phase injection, the result is unresolved rather than a rejection of astrophysical variability. TESS has not resolved the candidate's identity or novelty.

No period-search algorithm was changed, no fallback endpoint or extra sector was queried, no external catalogue was resubmitted, and no candidate state was promoted. The p663 candidate remains `unresolved`; its novelty remains `insufficiently_checked`.

## Reproduction and evidence

Run `retrieve.py`, `analyze.py`, then (only when any sector fails the period screen) `injection.py` with the committed plan and the recorded `ULTRA_DATA_DIR` / `ULTRA_HATS_DIR` locations. Real-data commands must retain the repository's systemd memory and CPU limits. Machine-readable results and request hashes are in `evidence/retrieval.json`, `evidence/analysis.json`, and `evidence/injection.json`. Raw TESS files are stored outside Git under `$ULTRA_DATA_DIR/tesscut/p663-ZTFDR-702215300007420/`.

## Limits

The Gaia response returned 50 sources and did include the known VSX neighbour. The period search's descriptive FAP values are not calibrated for TESS. Two sectors, one aperture, and one injection phase do not characterize all TESS sensitivity or blending. An unrestricted VizieR all-catalogue search remains incomplete. Independent human review remains necessary.
