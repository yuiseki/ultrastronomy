# Exploratory p490 TESSCut reanalysis: respect the pre-subtracted pixel flux

**Status:** exploratory and post-data. This plan was written after inspecting the Sector 0019 TESSCut FITS and the output of the original fixed plan. It cannot replace that plan, provide a confirmatory test, or promote the candidate.

## Reason for a separate analysis

The original `plan.md` prespecified subtracting a per-pixel background estimated from the cutout border. The returned SPOC `FLUX` data are calibrated and background-subtracted; Astrocut's `FLUX_BKG` and `FLUX_BKG_ERR` columns are zero-filled. The original plan's second subtraction therefore produced a negative median aperture flux. Its period result is retained as a method failure and is not interpreted as a TESS non-detection.

## Fixed exploratory procedure

Use only the already downloaded Sector 0019 ZIP, identified by SHA-256 `1345f208b4ab20edfe3cf5ff728a505dcbe8e937ea462e608b30bab2c9bc52bb`. Do not make another network request or retrieve another sector. Confirm and record the FITS `BACKAPP` header. Reuse the fixed coordinate, WCS-derived nearest pixel, 3×3 aperture, `QUALITY == 0` and finite time/flux/error filter, 0.5-day gap split, five-day second-order Savitzky–Golay detrend, and generalized Lomb–Scargle period range 0.1–10 days from the original plan. Change exactly one operation: sum the already background-subtracted `FLUX` in the aperture without estimating or subtracting the border again. Report the strongest full-range and 0.725654–0.755272-day peaks, aperture-flux scale, cadence and baseline. Do not report a calibrated FAP. This exploratory result is descriptive only and leaves all candidate states unchanged.

The TESS pixel flux definition is documented in the [TESS Science Data Products Description Document](https://archive.stsci.edu/files/live/sites/mast/files/home/missions-and-data/active-missions/tess/_documents/EXP-TESS-ARC-ICD-TM-0014-Rev-F.pdf); Astrocut documents its TPF `FLUX_BKG` fields as zero-filled in [Astrocut File Formats](https://astrocut.readthedocs.io/en/v0.12.1/astrocut/file_formats.html).
