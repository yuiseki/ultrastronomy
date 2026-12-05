# ZTFDR-841207100001481: TESS Sector 14 follow-up

**Result: the predeclared full-range period and spatial-localization criteria both failed.** The candidate remains scientifically `unresolved`; novelty remains `insufficiently_checked`. This does not show that the ZTF signal is false or that the object is new.

## Data and analysis

The single TESSCut request returned HTTP 200 and a 3,127,940-byte FITS ZIP (SHA-256 `469ba77353ba8ce3c67e9732851c8b97770edcef228c2e19e1a96a99d8063a71`). The raw archive is outside Git. Sector 14, camera 4 / CCD 3 supplied 1,237 `QUALITY == 0` aperture cadences over 26.813 days, with median cadence 0.020813 day. The WCS places the target at `(5.264, 5.490)` zero-based pixels. `BACKAPP=0`; no spatial background was estimated or subtracted.

For the locked ZTF period `0.740389 d`, the TESS series' strongest peak within ±2% was `0.730967 d` (power `0.01052`). The full 0.1–10 day search instead peaked at `0.997453 d` (power `0.34869`), outside the locked interval. The period recurrence rule therefore fails. No nominal TESS periodogram FAP is treated as calibrated significance.

At the preselected ZTF frequency, the central 5×5 amplitude-weighted centroid was `(4.997, 5.000)`, close to the WCS target, but the central-to-outer median amplitude ratio was only `1.0015`, below the required `2.0`. The central and outer phase resultants were `0.999945` and `0.999954`; the modulation is nearly as phase-coherent outside the target region as within it. The localization rule therefore fails and does not support a source-specific signal.

## Interpretation and limits

This is an inconclusive independent-survey result. The 0.997-day cutout-wide peak may reflect common-mode or instrumental structure, but this one target cannot identify its cause. The target has a Gaia neighbor 9.160 arcsec away, smaller than a TESS pixel; source attribution is additionally unresolved. We did not inject the ZTF amplitude into TESS data, so the failure is not evidence of adequate sensitivity and does not justify rejecting the candidate. No novelty, ATLAS queue, external-registration, or human-work state changed.

The TESS archive/analysis artifact is a single-sector pilot, not a calibrated FAP study and not independent proof of a new variable star. The ZTF candidate's two-band recurrence remains discovery evidence only.

## Reproduction

The locked request and analysis are in `retrieve.py` and `analyze.py`; raw FITS remains outside Git. Reproduction requires the recorded public TESSCut response hash. Coverage metadata and its response hash are preserved in the companion `tess-coverage` study. Sources: [MAST TESSCut documentation](https://mast.stsci.edu/tesscut/docs/getting_started.html), [Astrocut FITS format](https://astrocut.readthedocs.io/en/v0.12.1/astrocut/file_formats.html), Brasseur et al. (2019), DOI [10.3847/1538-3881/ab3461](https://doi.org/10.3847/1538-3881/ab3461).
