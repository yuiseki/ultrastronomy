# Method correction for the p490 Sector 19 TESSCut study

This note preserves two post-retrieval interpretation errors without rewriting their committed plans or evidence.

1. `analyze.py` followed the original border-background plan and produced a negative median 3×3 net flux. This is a warning that the local border median was not a valid background estimate for that crowded cutout; the resulting division by the trend and periodogram are uninterpretable. The study has not established whether the negative value arose from local source contamination, a spatial background gradient, or another reduction detail.
2. `exploratory-reanalysis.md` and `explore_prebgsub_flux.py` incorrectly assumed SPOC cutout `FLUX` was already background-subtracted. The actual FITS has `BACKAPP = false`; the TESS product document uses that flag for whether background is subtracted. Astrocut fills `FLUX_BKG` with zeros in its cutout TPF format, so that field is not an estimate. The no-background-suppression periodogram is therefore also uninterpretable and is not a TESS non-detection.

The subsequent `pixel-modulation-exploratory-plan.md` avoids estimating a spatial background and fits the preselected frequency independently in each pixel after additive temporal detrending. Although written before that calculation, it was **not committed until after the calculation had run**, so this process does not qualify as a precommitted analysis. It remains exploratory and does not promote the object. The earlier files and outputs remain available as a complete record of the analysis path.

References: [TESS Science Data Products Description Document](https://archive.stsci.edu/files/live/sites/mast/files/home/missions-and-data/active-missions/tess/_documents/EXP-TESS-ARC-ICD-TM-0014-Rev-F.pdf) and [Astrocut FITS format documentation](https://astrocut.readthedocs.io/en/v0.12.1/astrocut/file_formats.html).
