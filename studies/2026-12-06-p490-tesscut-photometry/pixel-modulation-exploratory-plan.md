# Exploratory Sector 19 pixel modulation map for p490

**Status:** exploratory, designed after retrieval and inspection of the TESSCut product and earlier trial reductions. It is not a confirmatory test and cannot change the candidate state. No new data request is allowed.

## Question and fixed inputs

Using only the previously retrieved 11×11 Sector 0019 TESSCut cube (SHA-256 `1345f208b4ab20edfe3cf5ff728a505dcbe8e937ea462e608b30bab2c9bc52bb`), does modulation at the already known ZTF r period have its largest pixel response near the WCS position of Gaia DR3 `204779784365334528`? This is a spatial diagnostic for source-attribution risk, not a blind period search.

The fixed source position is RA `71.2705841°`, Dec `+43.6400909°`, with WCS coordinate `(x,y)=(5.03958,5.35101)` in zero-based pixels. The fixed trial period is `0.740463 d` from the existing ZTF record. No target, sector, frequency, pixel aperture, or comparison set will be changed after this plan.

## Procedure

1. Use `QUALITY == 0` and finite time and pixel flux. Split at time gaps greater than 0.5 d.
2. For each of the 121 pixels, subtract a per-segment second-order Savitzky–Golay trend using a 5-day window, in **additive flux units**. Do not estimate a spatial background from other pixels and do not divide by a trend that could be zero or negative. Do not sigma-clip.
3. At fixed frequency `1 / 0.740463 d⁻¹`, fit each pixel's detrended values by unweighted least squares to a constant plus sine and cosine terms. Record the semi-amplitude `sqrt(sine² + cosine²)`, phase, and number of valid cadences per pixel. No periodogram scan or FAP is computed.
4. Report the full 11×11 semi-amplitude map, the maximum-amplitude pixel and its offset from the WCS target position, and the amplitude-weighted centroid of pixels in the central 5×5 region. Also report the distribution of phases, but do not claim that a spatially coherent pattern proves a unique Gaia-source attribution.
5. Do not change any candidate state from this exploratory map. A mismatch, low amplitude, or ambiguous/multi-pixel pattern is descriptive and cannot exclude the signal in other sectors or establish a non-detection.

## Data-product note

The TESS SPOC data-product document describes calibrated FFI pixels and notes the `BACKAPP` state. The observed Astrocut cutout reports `BACKAPP = false`; Astrocut's zero-filled `FLUX_BKG` columns are not a background estimate. These details do not establish a correct local background model for this crowded field; this pixel-wise additive fit avoids making one. See the [TESS Science Data Products Description Document](https://archive.stsci.edu/files/live/sites/mast/files/home/missions-and-data/active-missions/tess/_documents/EXP-TESS-ARC-ICD-TM-0014-Rev-F.pdf) and [Astrocut file-format documentation](https://astrocut.readthedocs.io/en/v0.12.1/astrocut/file_formats.html).
