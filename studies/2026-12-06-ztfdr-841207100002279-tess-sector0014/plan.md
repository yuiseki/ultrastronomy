# Preregistered TESS Sector 14 follow-up: ZTFDR-841207100002279

## Question
Does the ZTF DR24 two-band signal at 0.365814 d recur in one independent TESS Sector 14 cutout, and is any recurrence localized to the positional Gaia/TIC source rather than common across the cutout?

This is a targeted, single-sector validation pilot. The ZTF candidate has r=0.365814 d and g=0.365802 d, 845 and 808 epochs, and a Gaia DR3 match (1070847187841357696) at 0.107 arcsec / TIC 147605441 at 0.228 arcsec. These associations identify a likely counterpart but do not prove that it produces the ZTF variability.

## Frozen retrieval
- One MAST TESSCut request, Sector 14 only, centered on ZTF coordinates RA=144.8022614°, Dec=+69.0230637°.
- Request one 11×11 pixel cutout. Maximum response 128 MiB, timeout 120 s, zero retries. Save raw response outside Git and commit only request metadata and SHA-256.
- If the request fails or returns no usable FITS product, stop this pilot and record the failure; do not retry the same request.

## Frozen analysis
- Use only finite cadences with `QUALITY == 0`; sort by time. Do not choose a different sector or alter the extraction after seeing the result.
- Use the fixed 3×3 aperture centered on the WCS target pixel. Split at gaps over 0.5 d and subtract a centered quadratic trend using a fixed 5 d window, matching the prior single-sector pilot method.
- Calculate a Lomb–Scargle periodogram over 0.1–10 d with five samples per peak. The recurrence criterion passes only if the baseline is at least 20 d, at least 1,000 aperture cadences remain, and the full-range maximum lies within ±2% of 0.365814 d.
- At the frozen frequency 1/0.365814 d, fit each pixel with a sinusoid after the same fixed detrending. Localization passes only if the central 5×5 amplitude-weighted centroid lies within 1.5 pixels of the WCS target and the central-to-outer median amplitude ratio is at least 2.0.
- The candidate is independently supported by this pilot only if both recurrence and localization criteria pass. Failure of either criterion is inconclusive unless injection/recovery establishes sensitivity; do not reject the candidate based on this pilot alone.
- Do not interpret a nominal TESS periodogram FAP as calibrated significance. Do not change the ZTF algorithm or candidate novelty/external-registration state.

## Provenance and limits
Record request parameters, UTC time, status, byte count, SHA-256, TESS sector/camera/CCD, quality counts, cadence baseline, WCS position, periodogram result, pixel-localization metrics, and exclusions. Preserve the raw archive outside Git. This one candidate-selected TESS test is confirmatory follow-up only for the stated locked period and does not estimate population-level detection performance or establish novelty.

## Execution boundary
No ATLAS request is authorized by this plan: the candidate's VizieR inventory is incomplete, including an error for one catalog query. A later ATLAS request requires the existing novelty gate to be satisfied. No other external archive will be queried in this study.
