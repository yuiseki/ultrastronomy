# p489 TESSCut Sector 19 follow-up

**Result: the locked independent-period and source-localization criteria both failed.** The candidate remains scientifically `unresolved`; catalogue novelty remains `insufficiently_checked`. The result does not establish that the ZTF signal is false or that the source is new.

## Data and execution

The single planned MAST TESSCut request returned HTTP 200 and a 2,911,938-byte FITS ZIP, SHA-256 `3acdd7cb5e30970611eea9e661d051693bd3933a8ffdd199ec6bab3dd2df7c2a`. The raw archive is outside Git. Sector 19 supplied 1,124 `QUALITY == 0` cadences over 25.041 days at a median 0.020813-day cadence. The FITS WCS places the Gaia target at `(5.345, 5.440)` zero-based pixels. The fixed 3×3 aperture retained all 1,124 quality-zero cadences. `BACKAPP = 0`; no spatial background was estimated or subtracted.

The locked ZTF period `0.102647 d` is sampled by about 4.9 cadences per TESS cycle. After fixed 5-day additive quadratic detrending, the full 0.1–10-day generalized Lomb–Scargle maximum was **2.634787 d** (power 0.08019), not within ±2% of the ZTF period. The strongest peak in the locked interval was 0.101257 d (power 0.000414), but the plan requires the full-range maximum to recur.

The fitted modulation map at the preselected ZTF frequency had a central 5×5 amplitude-weighted centroid `(5.000, 4.993)`, close to the WCS target, but its central-to-outer median amplitude ratio was only **1.028**, below the predeclared 2× threshold. Central and outer phase resultants were both high (`0.99796` and `0.99757`), so the weak response was not spatially isolated. The decision rules therefore fail; no nominal FAP is treated as calibrated.

## Interpretation and limits

This is an inconclusive independent-survey result. Sensitivity to the ZTF amplitude was not established, so the candidate is not transitioned to `rejected`. TESS's coarse pixels cannot establish unique Gaia-source attribution. No novelty, external-registration, or ATLAS queue state changed.

The p489 and p492 cutouts are both from Sector 19 camera 1 / CCD 2 and have the same full-range maximum period to the displayed precision (2.634787 d). This post-hoc cross-target coincidence is a possible shared time-series feature, not proof of its instrumental cause; neither locked candidate frequency was independently recovered as the full-range maximum. A dedicated common-mode study would need its own exploratory label and plan.

## Reproduction

The exact request and fixed analysis are in `retrieve.py` and `analyze.py`. The retrieval manifest and aggregate measurements are in `evidence/`; raw FITS remains outside Git. Reproduction requires the same public MAST cutout and verifying the SHA-256 above before analysis.

Sources: [MAST TESSCut documentation](https://mast.stsci.edu/tesscut/docs/getting_started.html), [Astrocut FITS format](https://astrocut.readthedocs.io/en/v0.12.1/astrocut/file_formats.html), [TESS Science Data Products Description Document](https://archive.stsci.edu/files/live/sites/mast/files/home/missions-and-data/active-missions/tess/_documents/EXP-TESS-ARC-ICD-TM-0014-Rev-F.pdf).
