# p492 TESSCut Sector 19 independent time-series check

**Mode:** prospective independent-data follow-up of an unresolved exploratory ZTF signal. The p492 TESS pixel product has not been requested or inspected. The novelty check remains incomplete; this study makes no novelty claim and does not request ATLAS data.

## Fixed target and test

- ZTF DR24 object: `ZTFDR-743203400002775`.
- Gaia DR3: `204904574637476096`; TIC: `391706127`.
- J2000 position: RA `71.6894608°`, Dec `+44.7305565°`; TIC Tmag `16.508`.
- Pre-existing ZTF evidence: r period `1.727203 d` (`log10 FAP = -15.578`, 808 points); g period `1.727412 d` (`log10 FAP = -3.203`, 486 points). These are discovery data, not independent evidence.
- **Question:** does an independent TESS Sector 19 pixel time series show a period close to the locked ZTF period, and is its modulation localized near the Gaia position rather than common across the cutout?
- Sector 19 is fixed because the prior p490 TESSCut metadata request in this nearby field listed it; this does not guarantee coverage at this target.

## Fixed request and retention

After this plan is committed, make one GET to the official MAST TESSCut `astrocut` endpoint for the fixed coordinate, Sector 19, and an 11×11 pixel cutout. Timeout 120 seconds, one request, no retry or fallback. Read at most 128 MiB and accept only a FITS cutout ZIP. Keep the raw archive outside Git at `/Workspaces/tmp/_datasets/ultrastronomy/tesscut/`. In Git retain request parameters, UTC, HTTP status, byte count, SHA-256, archive member names, and aggregate time/quality counts; do not commit the raw archive or pixel arrays.

## Frozen analysis and interpretation

1. Use the returned FITS WCS to identify the nearest target pixel. Use `FLUX` as delivered, with no estimated or subtracted spatial background. Select finite-time cadences with `QUALITY == 0`; if QUALITY is missing, stop and report the incompatibility. Keep all pixels and the fixed centered 3×3 aperture.
2. Split at gaps greater than 0.5 day. Remove an additive quadratic local trend using a fixed 5-day window in each segment. Do not tune apertures, masks, or windows after viewing results.
3. On the summed 3×3 aperture flux, run a generalized Lomb–Scargle frequency scan over periods 0.1–10 days. Record the strongest full-range period and the strongest peak in the locked ±2% interval around `1.727203 d`. Do not interpret a nominal periodogram FAP as calibrated significance.
4. Independently fit sine and cosine terms at the locked `1.727203 d` frequency in each pixel after the same additive detrending. Record the amplitude map, WCS target pixel, central 5×5 amplitude-weighted centroid, and phase concentration in central versus outer pixels. This is a localization diagnostic, not a significance calculation.
5. Call the independent period test supportive only when there are at least 20 days and 1,000 quality-zero cadences and the full-range 3×3 aperture maximum is within 2% of `1.727203 d`. Call source localization supportive only when the central 5×5 amplitude centroid is within 1.5 pixels of the WCS target and its median fitted amplitude is at least twice the outer-pixel median. Both must pass to add TESS period support; even then the coarse TESS pixels cannot establish unique Gaia-source attribution. Failure of these conditions is inconclusive unless sensitivity can be demonstrated independently.
6. Novelty remains `insufficiently_checked`; external registration is unchanged. This analysis cannot establish a new object. No algorithm or historical candidate record is replaced.

If the cutout is unavailable, incompatible, or too short, preserve the failure and leave the candidate `unresolved`. No alternate sector, survey, or second request is part of this study.

Source documentation: <https://mast.stsci.edu/tesscut/docs/getting_started.html>, <https://astrocut.readthedocs.io/en/v0.12.1/astrocut/file_formats.html>.
