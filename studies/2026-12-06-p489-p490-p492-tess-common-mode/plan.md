# Retrospective exploratory comparison of Sector 19 TESS peaks for p489/p490/p492

**Mode:** retrospective and exploratory. The three targets, their TESS Sector 19/camera 1/CCD 2 association, and the repeated approximately 2.634787-day full-range maxima for p489 and p492 were known before this plan. This plan fixes a limited comparison of already-recorded aggregate outputs; it is not confirmatory and cannot change a candidate state.

## Fixed inputs and question

Use only the committed aggregate evidence already produced by the individual p489, p490, and p492 Sector 19 studies:

- `studies/2026-12-06-p489-tesscut-followup/evidence/analysis.json`
- `studies/2026-12-06-p490-tesscut-photometry/evidence/analysis.json`
- `studies/2026-12-06-p490-tesscut-photometry/evidence/pixel-modulation.json`
- `studies/2026-12-06-p492-tesscut-followup/evidence/analysis.json`

No raw FITS, pixel series, external service, or newly downloaded data will be read or requested.

Question: do the p489 and p492 full-range periodogram maxima agree to the precision recorded, and do their already-reported localization summaries distinguish a source-localized periodic signal from a feature common to the same TESS detector segment? p490 is included as the third same-detector target context; its fixed-frequency pixel map pertains to its own ZTF period and is not a test of the 2.634787-day feature.

## Fixed comparison

1. Record the exact full-range peak period and power for all targets when present, along with sector, camera, CCD, time baseline, and quality-cadence count from existing evidence.
2. For p489 and p492, calculate the absolute difference between peak periods and powers. Treat a period match only as a repeated numerical maximum, not as evidence of a shared physical or instrumental cause.
3. Compare the previously recorded central-to-outer amplitude ratios for p489/p492 and the previously recorded p490 fixed-ZTF-frequency pixel-map summary. Do not recompute periodograms or pixel fits.
4. Do not infer detector common-mode causation from only two matching targets. No independent same-CCD control sample was selected in advance, and the object selection and comparison are outcome-informed.
5. Leave scientific support, novelty, external registration, and human-queue states unchanged regardless of the comparison. Report missing fields as unavailable rather than deriving defaults.

## Interpretation boundary

This comparison can document a repeated peak in the already-reviewed cutouts and clarify whether the current summaries localize it. It cannot distinguish true astrophysical periods from shared cadence/systematic effects, establish a detector artifact, calibrate FAP, or establish a non-detection. Any broader common-mode test would require a separately preregistered control sample and access to existing data under a bounded computation.
