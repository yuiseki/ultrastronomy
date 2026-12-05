# p492 TESSCut Sector 19 follow-up

**Result: independent recurrence and source localization were not supported under the locked criteria.** The existing candidate remains scientifically `unresolved`; catalogue novelty remains `insufficiently_checked`. This is not a rejection of the ZTF signal and does not establish whether the object is new.

## Data and execution

After committing the plan, one fixed MAST TESSCut request returned HTTP 200 and a FITS ZIP of 2,911,938 bytes. Its SHA-256 is `61268166316a0af0910ab018faf5e629f206fdddb7f178b13195af5db35e7736`; the raw file remains outside Git. The cutout is TESS Sector 19. It contains 1,124 `QUALITY == 0` cadences over 25.041 days, with median cadence 0.020813 days. The target maps to zero-based pixel `(5.328, 5.781)`; the fixed 3×3 aperture contains 1,124 complete cadences. The FITS has `BACKAPP = 0`; no spatial background subtraction was applied.

The fixed 5-day additive quadratic detrending split the series into segments of 569 and 555 cadences. The full 0.1–10 day generalized Lomb–Scargle maximum was at **2.634787 days** (power 0.07895), outside the locked ±2% window around the ZTF period 1.727203 days. The strongest peak inside that window was 1.703016 days (power 0.02159), but the plan requires the full-range maximum to recur, so this is not a pass.

The period-specific pixel map has a central 5×5 amplitude-weighted centroid at `(4.995, 5.995)`, within 0.40 pixel of the WCS target. However, its median fitted amplitude was 0.999 times the outer-pixel median, failing the fixed 2× localization threshold. Phase was coherent both centrally and outside (`R=0.9999` and `R=0.9462`), so the image does not isolate the modulation to the target. No periodogram FAP was interpreted as calibrated significance.

## Interpretation and limits

The plan's period and localization criteria both fail. Because sensitivity to a signal of the observed ZTF amplitude was not independently demonstrated, this result is **inconclusive**, not a scientifically justified `rejected` transition. TESS's coarse pixels also prevent unique Gaia-source attribution. The candidate history is copied without a state change; no novelty, registration, or ATLAS queue status changed. No algorithm or previous result was replaced.

## Reproduction

The fixed request and analysis are in `retrieve.py` and `analyze.py`; the raw public cutout is intentionally not stored in Git. The retrieval manifest and aggregate analysis are in `evidence/`. Reanalysis requires obtaining the exact Sector 19 cutout and verifying the SHA-256 above before running the analysis under the plan's resource limits.

Sources: [MAST TESSCut documentation](https://mast.stsci.edu/tesscut/docs/getting_started.html), [Astrocut FITS format](https://astrocut.readthedocs.io/en/v0.12.1/astrocut/file_formats.html), [TESS Science Data Products Description Document](https://archive.stsci.edu/files/live/sites/mast/files/home/missions-and-data/active-missions/tess/_documents/EXP-TESS-ARC-ICD-TM-0014-Rev-F.pdf).
