# p490 candidate TESSCut Sector 19 follow-up

## Data retrieval

The single pre-planned MAST TESSCut request succeeded (HTTP 200) for Sector 0019, a single 11×11 pixel cutout. The ZIP was 2,911,938 bytes with SHA-256 `1345f208b4ab20edfe3cf5ff728a505dcbe8e937ea462e608b30bab2c9bc52bb`; its FITS member was `tess-s0019-1-2_71.270584_43.640091_11x11_astrocut.fits`. The raw ZIP remains outside Git at the path in `evidence/retrieval.json`. The file covers BTJD 1816.089–1841.141, with 1,155 total cadences and 1,124 `QUALITY == 0` finite cadences spanning 25.041 days. Median cadence was 0.020813 d. The requested coordinate maps to zero-based pixel (5.040, 5.351), nearest pixel (5, 5).

## Fixed-plan method failure

The original pre-registered plan proposed estimating a new background from the cutout border and subtracting it from `FLUX`. This cutout is derived from SPOC FFIs, not a SPOC target-pixel light curve. Its FITS header reports `BACKAPP = false`; Astrocut's `FLUX_BKG` column is zero-filled rather than a measured background. The prescribed border subtraction yielded a negative median 3×3 net flux (−51.71 e−/s), showing that the cutout-border median was not a valid local background estimate for this field. The reason—crowding, a spatial gradient, or another reduction detail—was not resolved. The original-plan ratio detrending and periodogram in `evidence/analysis.json` are therefore **not interpreted as a detection or non-detection**.

## Post-data method corrections and pixel-modulation diagnostic

The first attempted correction (`explore_prebgsub_flux.py`) removed background subtraction based on an incorrect reading of the product type. The actual FITS has `BACKAPP = false`, and the raw-aperture periodogram is therefore also uninterpretable. Its reported full-range maximum was 3.250381 d (power 0.09824); the strongest peak in the fixed ZTF interval was 0.738594 d (power 0.01890). These are retained as diagnostics, not a TESS non-detection. The interpretation and process corrections are in `method-correction.md`; earlier plans and outputs were not rewritten.

A third, strictly exploratory pixel-wise diagnostic fits the preselected ZTF frequency after additive temporal detrending, without estimating a spatial background. The maximum fitted amplitude is 3.859 e−/s at pixel (5,6), 0.65 pixel from the target WCS position; the central-5×5 amplitude-weighted centroid is (5.007, 5.154). The central 5×5 median amplitude is 2.459 e−/s versus 2.246 e−/s outside that region. Outer pixels show highly coherent phase at this frequency (circular resultant length 0.993; mean phase −1.508 rad), close to the central 5×5 coherence (0.995). This is a broad common-mode response with modest central contrast, not clean independent support attributable to the Gaia source. The pixel plan was committed after this calculation ran, so the diagnostic is post hoc and not confirmatory. No FAP is computed or interpreted.

The study is **inconclusive for independent TESS validation**. One sector does not exclude variability in other sectors, and TESS's 21-arcsec pixels can blend sources. No candidate state was changed: Gaia DR3 `204779784365334528` remains `unresolved`, its novelty remains `insufficiently_checked`, and external registration is unchanged. No ATLAS request or catalogue submission was made.

## Reproduction and evidence

- `plan.md`: fixed one-request prospective plan, committed before retrieval.
- `retrieve.py`: one-shot bounded request; refuses to repeat when evidence or raw product exists.
- `evidence/retrieval.json`: request parameters, timestamp, status, response size/hash, and ZIP member metadata.
- `analyze.py` / `evidence/analysis.json`: original fixed method and its uninterpretable border-subtraction result.
- `exploratory-reanalysis.md`: post-data plan containing the mistaken assumption that `FLUX` was background-subtracted; see the correction note.
- `explore_prebgsub_flux.py` / `evidence/exploratory-prebgsub-analysis.json`: retained but uninterpretable no-background rerun.
- `pixel-modulation-exploratory-plan.md`: exploratory plan; committed after the calculation and not confirmatory.
- `pixel_modulation.py` / `evidence/pixel-modulation.json`: fixed-frequency amplitude and phase map.
- `method-correction.md`: explicit corrections and process history.
- `candidates.json`: unchanged source history; no state transition.

The [TESS Science Data Products Description Document](https://archive.stsci.edu/files/live/sites/mast/files/home/missions-and-data/active-missions/tess/_documents/EXP-TESS-ARC-ICD-TM-0014-Rev-F.pdf) documents FFI products and the `BACKAPP` flag; [Astrocut FITS format documentation](https://astrocut.readthedocs.io/en/v0.12.1/astrocut/file_formats.html) explains that its cutout `FLUX_BKG` fields are zero-filled.
