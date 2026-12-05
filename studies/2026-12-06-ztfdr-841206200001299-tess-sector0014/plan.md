# Preregistered TESS Sector 14 follow-up: ZTFDR-841206200001299

## Question
Does the ZTF DR24 signal at 1.544043 d recur in an independent TESS Sector 14 cutout, and is any recurrence localized near the matched Gaia/TIC source?

The patch record reports r=17.8802, 820 r epochs, P=1.544043 d and log10(FAP)=-13.464. A clean g-band counterpart has 587 epochs, P=1.547219 d and log10(FAP)=-1.466; the period is close, but the g-band FAP is weak. Gaia DR3 1070887977147559680 is matched at 0.053 arcsec (RUWE 1.028); TIC 142443022 is matched at 0.097 arcsec (Tmag 17.219). These positional associations do not establish which source produces the ZTF signal.

## Frozen retrieval
- Make one MAST TESSCut request for Sector 14, centered at RA=146.5930176°, Dec=+69.1621246°.
- Request one 11×11 pixel cutout. Maximum response 128 MiB, timeout 120 s, zero retries. Save raw response outside Git and commit only request metadata and SHA-256.
- If the request fails or returns no usable FITS product, stop this pilot and record the failure; do not repeat the request or switch sectors.

## Frozen analysis
- Use finite cadences with `QUALITY == 0`, sort by time, and retain the fixed 3×3 aperture centered on the WCS target pixel.
- Split at gaps over 0.5 d and subtract a centered quadratic trend using a fixed 5 d window.
- Calculate a Lomb–Scargle periodogram over 0.1–10 d with five samples per peak. The recurrence criterion passes only if the baseline is at least 20 d, at least 1,000 aperture cadences remain, and the full-range maximum lies within ±2% of 1.544043 d.
- At the frozen frequency 1/1.544043 d, fit each pixel after the same fixed detrending. Localization passes only if the central 5×5 amplitude-weighted centroid lies within 1.5 pixels of the WCS target and the central-to-outer median amplitude ratio is at least 2.0.
- Independent support requires both recurrence and localization criteria to pass. Failure of either is inconclusive unless a separate sensitivity experiment establishes adequate recovery; this pilot does not include injection/recovery.
- Do not interpret a nominal TESS FAP as calibrated significance, alter the ZTF algorithm, or change novelty/external-registration states.

## Provenance and limits
Record request parameters, UTC time, status, byte count, SHA-256, TESS sector/camera/CCD, quality counts, cadence baseline, WCS position, periodogram result, pixel-localization metrics, and exclusions. Preserve the raw archive outside Git. This targeted test does not estimate population-level sensitivity or establish novelty. The candidate's all-catalogue VizieR inventory is incomplete, so this plan does not authorize ATLAS.

## Execution boundary
No other archive is queried in this study. No retries or alternative-sector requests are made.
