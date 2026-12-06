# Retrospective comparison of p489/p490/p492 Sector 19 TESS summaries

## Result

This outcome-informed comparison read four already-committed aggregate JSON summaries only. It did not read raw FITS or pixel time series and requested no external data. The program and input-file SHA-256 digests are recorded in `evidence/aggregate-comparison.json`.

All three cutouts are from Sector 19, camera 1, CCD 2, and each analyzed 1,124 quality-zero cadences over 25.041 days. The p489 and p492 full-range maxima are exactly the same stored value, 2.6347872213 days; their powers are 0.0801881 and 0.0789457 (absolute difference 0.0012425). p490's full-range maximum is 0.464554 days with power 0.0080573, so its strongest peak is different.

The spatial ratios already recorded for p489 and p492 were measured at their separate ZTF-locked periods (0.102647 and 1.727203 days), not at the repeated 2.634787-day maximum. Those ratios are 1.028 and 0.999, respectively. Their phase resultants also compare central and outer pixels at those candidate-specific frequencies. p490's exploratory pixel map was fit at its ZTF-locked 0.740463-day frequency; its amplitude-weighted central centroid was (5.0066, 5.1544) pixels and its maximum was 0.650 pixels from the target. These diagnostics do not localize or test the repeated 2.634787-day peak.

## Interpretation and limits

The exact repeated p489/p492 periodogram maximum on the same detector segment is a reason to investigate a shared cadence or processing feature. This comparison cannot establish that cause: the targets were selected after their results were seen, only two objects share the repeated maximum, no same-detector control sample was fixed, and the period-localization statistics are at other frequencies. Similar peak powers do not establish common origin. A real astrophysical period, an observing-window response, reduction effects, and chance peak agreement remain unresolved alternatives.

The existing TESS checks remain inconclusive for all three targets. Scientific support, novelty, external registration, and human-queue states are unchanged. No algorithm or historical record was replaced. A useful next study would first preregister an available same-sector/camera/CCD control sample and a comparison statistic, then determine whether existing local pixel data cover that sample; no further data retrieval is justified by this pilot alone.
