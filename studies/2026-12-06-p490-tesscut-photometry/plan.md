# p490 candidate TESSCut Sector 19 photometry follow-up

**Mode:** prospective independent-data validation. The target and one sector were selected from committed ZTF and TESSCut metadata records; no TESS pixel product or light curve has been inspected for this plan.

## Fixed target and question

- ZTF DR24 object: `ZTFDR-702215100018559`.
- Gaia DR3: `204779784365334528`; TIC: `391490272`.
- Position (J2000): RA `71.2705841°`, Dec `+43.6400909°`.
- Pre-existing ZTF periods: r `0.740463 d`, g `0.740496 d`; `catflags == 0`, 897 and 496 epochs respectively. TIC Tmag is 15.485.
- The committed TESSCut metadata query lists sectors 0019, 0059, 0073 and 0086. This study selects **Sector 0019 only**, the earliest listed sector, to avoid choosing a sector after inspecting photometric quality or a periodogram.
- Question: does a fixed-aperture TESS SPOC FFI cutout time series from Sector 0019 independently recover the pre-existing ZTF period?

## Frozen request and retention limits

After this plan is committed, make one HTTPS GET to the official MAST TESSCut astrocut endpoint for the fixed coordinates, `sector=19`, and an `11 × 11` pixel cutout. Timeout: 120 seconds; no retry. Do not request any other sector, target, TIC product, catalogue, or survey data in this study. Abort if the response exceeds 128 MiB or is not a FITS cutout ZIP. Save the raw ZIP outside Git under `/Workspaces/tmp/_datasets/ultrastronomy/tesscut/`; retain its request parameters, retrieval UTC, HTTP status, byte count, SHA-256, archive member names, and extracted observation time span/cadence counts in Git. Do not commit the raw ZIP or pixel arrays.

## Frozen analysis

1. Read only the returned Sector 0019 cutout. Use the FITS WCS to map the fixed target coordinates to the nearest pixel. The primary aperture is the centered `3 × 3` pixel square; estimate per-cadence background as the median flux per pixel in the outer cutout border and subtract nine times that median. Use only rows with finite time/flux/error and `QUALITY == 0` when that column exists; if no quality column exists, record that deviation and do not silently substitute another flag.
2. Split at time gaps greater than 0.5 d. In each segment, remove a fixed second-order Savitzky–Golay trend with a window corresponding to 5 d (largest odd sample count not exceeding segment length); segments shorter than the window are excluded and counted. Do not tune aperture, quality cuts, detrending window, or period bounds from the resulting curve.
3. Search the detrended flux with a generalized Lomb–Scargle periodogram over 0.1–10 d. Report the strongest full-range peak and the strongest peak in the frozen ±2% interval around the ZTF r period (`0.725654–0.755272 d`), plus its period, amplitude, power, number of cadences, baseline and sector. Do not interpret a nominal periodogram false-alarm probability as calibrated significance.
4. Independent period recurrence is supported only if the TESS baseline has at least 20 d of good data and the full-range maximum lies within ±2% of 0.740463 d. A peak only in the targeted interval is not a pass. A pass can establish independent survey-level recurrence; it cannot establish that the variable source is the named Gaia object because the 21-arcsec TESS pixels can blend neighbors. No pass or failure changes novelty or external-registration state.
5. If the WCS, flux cube, cadence product or required fields differ from these assumptions, record the incompatibility and stop. Do not silently redesign the analysis after seeing the pixel data; a revised method requires a separately labeled exploratory study.

## Sources and interpretation boundary

The MAST TESSCut documentation describes coordinate/sector cutout requests, SPOC products, and ZIP FITS responses: <https://mast.stsci.edu/tesscut/docs/getting_started.html>. The earlier exact-TIC target-list and TGLC lookups that returned no rows do not imply no sky coverage. This study does not query ATLAS, VSX, SIMBAD or VizieR. Candidate novelty remains `insufficiently_checked`; external registration remains unchanged.
