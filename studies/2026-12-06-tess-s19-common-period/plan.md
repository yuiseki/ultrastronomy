# Exploratory TESS Sector 19 common-period diagnostic

- Date: 2026-12-06 (Asia/Tokyo).
- Mode: explicitly exploratory, post hoc. This plan was written after reports had already shown that the full-range Sector 19 maximum was 2.634787 d for p489 and p492. It is not confirmatory and cannot change candidate states.
- Fixed inputs: the already downloaded TESSCut Sector 19 11x11 ZIPs for p489 (Gaia DR3 `204768441352883968`), p490 (`204779784365334528`), and p492 (`204904574637476096`). No new external requests. Raw data remain outside Git at the study paths recorded in the retrieval scripts/manifests.
- Fixed frequency: 2.6347872213352788 d, selected from the previously reported p489/p492 full-range maxima before reading these pixel cubes for this diagnostic.

## Question and diagnostic

Test whether a sinusoidal component at that common period is spatially broad within each of the three cutouts, as a limited check of a shared-instrument/systematic hypothesis. This is not a calibration test and cannot identify the physical cause.

For each FITS cube, keep finite times with `QUALITY == 0`, sort by time, use the FITS WCS to locate that cutout's target, and independently detrend each pixel with the existing follow-up convention: local quadratic trend in a 5-day odd window, split at gaps greater than 0.5 d. Fit an unweighted sine/cosine plus intercept at the fixed frequency to each pixel with at least 1,000 valid detrended cadences. Report per-target median fitted amplitude in the target-centred 5x5 pixels and the remaining outer pixels, their ratio, the median resultant phase coherence for both regions, and the number of valid pixels. Preserve per-target geometry and input hashes. No uncertainty weighting, period search, FAP, threshold change, or source-state transition.

## Interpretation rule and limits

If all three cutouts have an outer-pixel median amplitude at least half their central median and outer-pixel circular phase resultant at least 0.8 at this fixed frequency, describe the response as spatially broad and consistent with a shared time-correlated feature. Otherwise report the observed pattern without claiming the shared-feature hypothesis was disproved. These cutouts may share observing time and detector, and p489/p492 motivated the frequency choice; the diagnostic has no independent null calibration and is vulnerable to selection bias. It cannot establish whether any target is variable, assign flux to a Gaia source, or reject a candidate. Candidate, novelty, registration, and human-queue states remain unchanged.

## Reproducibility

The analysis will read only the three existing local TESSCut ZIPs, verify each SHA-256 against its committed retrieval manifest, and save aggregate results and code in this study. No raw time-series data are copied into Git. The calculation will run under the repository's 8 GiB memory / 400% CPU resource limits.
