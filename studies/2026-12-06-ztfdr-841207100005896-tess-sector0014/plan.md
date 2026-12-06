# Exploratory TESS Sector 14 check: ZTFDR-841207100005896

## Question and context

Does an independent TESS Sector 14 pixel time series show a coherent modulation near the ZTF DR24 period of 20.036863 d, spatially centered on the candidate's Gaia/TIC position?

The frozen p599 record reports ZTF r: 846 epochs, median 15.5664 mag, P=20.036863 d, log10(FAP)=-21.108; and ZTF g: 809 epochs, median 17.0252 mag, P=20.095151 d, log10(FAP)=-6.935. The source coordinates are RA=145.1585388°, Dec=+68.5988312°. The cached TIC crossmatch is TIC 159504711 (Tmag=14.348). These are prior ZTF/catalogue metadata, not TESS measurements. VizieR all-catalogue coverage is incomplete; novelty remains `insufficiently_checked`, so ATLAS is not eligible under the current gate.

This is an **exploratory** follow-up: the sector was selected after a nearby candidate's Sector 14 cube had been examined and a common approximately 0.997-day peak was reported. That field context can bias interpretation. This study cannot serve as a blind/confirmatory validation, and a TESS pixel signal cannot alone identify the Gaia source.

## Frozen retrieval

- Make one MAST TESSCut request for Sector 14 centered on RA=145.1585388°, Dec=+68.5988312°.
- Request one 11×11 pixel cutout; maximum response 128 MiB, timeout 120 s, zero retries.
- Store the raw archive outside Git under the existing ultrastronomy dataset directory. Commit only request metadata, response hash, and derived metrics.
- If the request fails, returns an error, or contains no usable FITS cutout, record it and stop this study. No retry or alternate sector.

## Frozen analysis

- Keep finite cadences with `QUALITY == 0`, sort by time, use the fixed 3×3 aperture centered on the TESS WCS position of the target. Record all exclusions and cadence baseline.
- Search the full period interval 0.5–30 d using Lomb–Scargle with five frequency samples per peak; record the full-range maximum and its difference from 20.036863 d. Also report power and fitted sinusoid amplitude at the fixed ZTF frequency.
- For the fixed frequency, fit each pixel after subtracting a least-squares linear trend (intercept and slope) over the full sector. Do not apply a short-window high-pass filter that would suppress a 20-day signal. Compute the amplitude-weighted centroid inside the central 5×5 pixels and the central-to-outer median amplitude ratio.
- The predeclared descriptive recurrence screen passes only when the finite cadence baseline is at least 25 d, at least 1,000 aperture cadences remain, and the full-range maximum is within ±2% of the fixed ZTF period. The localization screen passes only when the fixed-frequency centroid lies within 1.5 pixels of the target WCS position and central-to-outer median amplitude ratio is at least 2.0.
- Neither screen is a calibrated significance test. Because Sector 14 spans only about 1.3 cycles at 20 d and the nearby-candidate field context is known, any failure is inconclusive and even two passes provide exploratory evidence only. No status transition will be made without a separate review of attribution, sensitivity, and the novelty barrier.

## Provenance and limits

Record the request parameters and times, HTTP status, response length and SHA-256, FITS product identifiers, camera/CCD, quality-zero and aperture cadence counts, baseline, search maximum, fixed-frequency amplitude, centroid, and amplitude ratio. Preserve raw pixels outside Git. Do not interpret Lomb–Scargle FAP as calibrated. Do not change the ZTF algorithm, candidate novelty, external registration, or human-queue status. No ATLAS request is authorized by this study.

The current official VizieR status page reports degraded Strasbourg services during incident response; prior mirror/query failures remain incomplete evidence. Do not retry that service family as part of this TESS study.

## Sources

- Existing frozen ZTF result: `studies/2026-12-05-hats-n5-1902-p599/`.
- Existing TIC crossmatch: the p599 `evidence/external-cache.json` entry for `IV/39/tic82`.
- Official MAST TESSCut documentation: https://mast.stsci.edu/tesscut/docs/getting_started.html
- Official VizieR status: https://vizier.cds.unistra.fr/
