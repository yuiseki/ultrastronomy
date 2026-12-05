# p489 TESSCut Sector 19 independent time-series check

**Mode:** prospective independent-data follow-up of an unresolved exploratory ZTF signal. No p489 TESS pixel product has been requested or inspected. Novelty remains `insufficiently_checked`; no ATLAS data will be requested.

## Fixed target and question

- ZTF DR24 object: `ZTFDR-702215100044066`.
- Gaia DR3: `204768441352883968`; TIC: `391255162`.
- J2000 coordinates: RA `70.8016205°`, Dec `+44.0513535°`; TIC Tmag `15.374`.
- Locked ZTF result: r period `0.102647 d` (`log10 FAP = -12.858`, 897 points); g period `0.102648 d` (`log10 FAP = -5.627`, 495 points). These discovery measurements do not count as independent validation.
- **Question:** does a separate TESS Sector 19 pixel time series recover a period close to `0.102647 d`, with modulation localized near the Gaia source instead of common across the cutout?
- Sector 19 is fixed because a prior MAST TESSCut coverage query for a nearby p490 target listed it. This does not guarantee p489 coverage. At the sector's approximately 30-minute cadence, the locked period is sampled by about five cadences per cycle; cadence attenuation and pixel blending remain limitations.

## Frozen request and retention

After this plan is committed, make one GET to official MAST TESSCut `astrocut` for the fixed coordinates, Sector 19, and an 11×11 pixel cutout. Timeout 120 seconds; no retry, alternate sector, or fallback. Read at most 128 MiB and accept only a FITS cutout ZIP. Store the raw archive outside Git under `/Workspaces/tmp/_datasets/ultrastronomy/tesscut/`. In Git retain request parameters, UTC, HTTP status, response length and SHA-256, archive member names, and aggregate cadence/time counts. Do not commit the raw archive or pixel arrays.

## Frozen analysis and decision rule

1. Map the fixed coordinates with the returned FITS WCS. Use the delivered `FLUX` without estimated spatial background subtraction. Keep finite-time cadences with `QUALITY == 0`; missing QUALITY is an incompatibility and stops the analysis. Use the centered 3×3 aperture.
2. Split at gaps greater than 0.5 day and remove a fixed additive quadratic local trend with a 5-day window per segment. Do not tune the aperture, mask, or trend from the measured light curve.
3. Run generalized Lomb–Scargle on aperture flux for periods 0.1–10 days. Report the full-range maximum and maximum within ±2% of `0.102647 d`. Do not interpret nominal periodogram FAP as calibrated significance.
4. Fit sine/cosine modulation at the preselected frequency per pixel after the same detrending. Record the amplitude map, WCS target pixel, central 5×5 amplitude-weighted centroid and central/outer phase concentration. This is localization evidence, not a significance test.
5. Period recurrence passes only if at least 20 days and 1,000 quality-zero aperture cadences are available and the **full-range** maximum lies within ±2% of `0.102647 d`. Localization passes only if the central 5×5 centroid lies within 1.5 pixels of the WCS target and its median fitted amplitude is at least twice the outer-pixel median. Both must pass to add TESS period support. Even then, TESS's coarse pixels do not establish unique Gaia-source attribution.
6. If either condition fails, leave scientific support unresolved unless independent sensitivity is demonstrated; no negative result is converted into a rejection by default. Novelty stays `insufficiently_checked`, external registration does not change, and no discovery claim is made.

The earlier exact-TIC TESS-SPOC/TGLC zero-row result is not treated as proof of no sky coverage. Sources: <https://mast.stsci.edu/tesscut/docs/getting_started.html>, <https://astrocut.readthedocs.io/en/v0.12.1/astrocut/file_formats.html>.
