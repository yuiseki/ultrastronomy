# ZTFDR-841207100001481: TESS Sector 14 independent time-series follow-up

**Mode:** prospective independent-survey follow-up of an unresolved exploratory ZTF candidate. The p553 HATS result and Sector 14 coverage metadata were inspected before this plan. No Sector 14 flux or pixel data has been retrieved or inspected. The coverage check found the target in Sector 14, camera 4, CCD 3. Novelty remains `insufficiently_checked`; no ATLAS request is included.

## Fixed target and question

- ZTF DR24: `ZTFDR-841207100001481`; Gaia DR3: `1070861103535409280`; TIC: `147574859`.
- Fixed coordinates: RA `144.2073364°`, Dec `+69.1180801°`; TIC Tmag `17.327`.
- Discovery record: clean ZTF r, 846 epochs, median 17.9986 mag, P=`0.740389 d`, nominal `log10(FAP)=-25.601`; clean g, 794 epochs, P=`0.740456 d`, nominal `log10(FAP)=-10.696`. These are discovery-only results; the nominal FAP values are not independently calibrated.
- **Question:** does the fixed period recur in Sector 14 TESS FFI data, and is the periodic modulation concentrated near the Gaia position in the delivered pixel cutout?
- A cached Gaia DR3 cone match lists a source 9.160 arcsec from the target with G=19.824, versus target G=18.036. TESS's approximately 21-arcsec pixels cannot cleanly resolve this neighbor. Even a positive result may support only a blended-field signal, not unique Gaia-source attribution.

## Frozen request and retention

After this plan and both scripts are committed, make exactly one GET to official MAST TESSCut `astrocut` for RA `144.2073364`, Dec `69.1180801`, Sector `14`, and an 11×11 pixel cutout. Timeout 120 seconds; at most 128 MiB; no retry, other sector, or fallback. Store raw ZIP outside Git under `/Workspaces/tmp/_datasets/ultrastronomy/tesscut/`. In Git retain request parameters, UTC, HTTP status, response length and SHA-256, archive member names, and aggregate cadence/time counts only. Do not commit raw archive or pixel arrays.

## Frozen analysis and decision rule

1. Verify the raw archive hash against the retrieval manifest. Require exactly one FITS member, finite times, `QUALITY == 0`, and a 3-D `FLUX` cube. Missing `QUALITY` stops analysis. Use the FITS WCS and fixed centered 3×3 aperture; do not estimate/subtract a spatial background.
2. Split at gaps greater than 0.5 day and subtract a fixed additive quadratic local trend with a 5-day window per segment. No aperture, quality, or trend tuning from the measured light curve.
3. Run generalized Lomb–Scargle on aperture flux for periods 0.1–10 days. Report the full-range maximum and maximum within ±2% of the preselected `0.740389 d`. Do not interpret a nominal periodogram FAP as calibrated significance.
4. At the preselected frequency, fit the same sine/cosine model per pixel after identical detrending. Report amplitude map, WCS target pixel, central 5×5 amplitude-weighted centroid, and central/outer phase concentration. This is coarse localization evidence, not a significance test.
5. Period recurrence passes only if at least 20 days and 1,000 quality-zero aperture cadences are available and the full-range maximum lies within ±2% of `0.740389 d`. Localization passes only if the central 5×5 centroid is within 1.5 pixels of the WCS target and its median fitted amplitude is at least twice the outer-pixel median. Both must pass to record TESS support for a field-level periodic signal. Because the 9.160-arcsec neighbor is subpixel, this alone cannot establish which Gaia source varies.
6. A positive period plus localization result is reported as independent blended-field recurrence. Keep the target scientifically `unresolved` unless source attribution is separately supported; do not reject on a failed TESS criterion without a demonstrated sensitivity. Novelty, external registration, and human state do not change. No discovery claim follows from this single follow-up.

Sources: [MAST TESSCut documentation](https://mast.stsci.edu/tesscut/docs/getting_started.html), [Astrocut FITS format](https://astrocut.readthedocs.io/en/v0.12.1/astrocut/file_formats.html).
