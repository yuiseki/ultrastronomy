# ZTFDR-841207100001481: Pan-STARRS1 DR2 validation

**Result: the predeclared PS1 period-specificity rule failed.** The object remains scientifically `unresolved`; catalogue novelty remains `insufficiently_checked`. The PS1 data do not support a discovery claim, but this result alone does not reject the ZTF variability.

## Data and analysis

One anonymous MAST Pan-STARRS1 DR2 detection query returned HTTP 200 and 68 rows (95,896 bytes; SHA-256 `e9dac7442779e5b32ddf0ba4f4efde780075309eea96a1ee4b7daac57ef221a2`). All 68 matched the preselected mean-catalogue `objID=190941442073612429`, were within 1 arcsec, and passed the fixed positive-flux, positive-error and S/N≥5 cuts. Raw detection rows remain outside Git.

| Filter | Rows | Median error (mag) | Time span (days) |
|---|---:|---:|---:|
| g | 8 | 0.0225 | 1,449.1 |
| r | 11 | 0.0127 | 1,457.2 |
| i | 28 | 0.0096 | 1,775.1 |
| z | 9 | 0.0125 | 1,281.6 |
| y | 12 | 0.0320 | 1,418.1 |

The locked family was `0.740389`, `0.3701945`, and `1.480778 d`. The strongest of these had combined Δχ² `183.11` at `1.480778 d`. The strongest ±1% control was larger: Δχ² `232.53` at `0.732985 d`, just below the locked `0.740389 d`. In 10,000 within-filter standardized-residual permutations, 1,947 maxima equalled or exceeded the observed maximum; the finite empirical tail was `0.19478`. Therefore the predeclared criterion (locked-family maximum above neighboring controls and empirical tail ≤0.01) failed.

This permutation null keeps the observed times and uncertainties, but assumes exchangeable residuals within each filter and does not model time-correlated calibration errors. The result is not a calibrated universal false-alarm probability. The PS1 light curve is sparse and spans multiple years; its large fitted improvement at nearby frequencies does not establish recurrence at the ZTF period.

## Interpretation and limits

Pan-STARRS1 provides a higher-resolution positional counterpart check than the TESS pixels, and all rows match the fixed PS1 object. However, the period-specificity test failed. We have not established the PS1 amplitude sensitivity to the ZTF signal or modeled correlated survey systematics, so the candidate remains unresolved rather than rejected. No novelty, ATLAS queue, external-registration, or human-work state changed.

This is a one-object exploratory follow-up. Further independent validation requires a separately frozen test; the existing period result cannot be retroactively retuned. PS1 products and the archive should be acknowledged in any scholarly use according to [MAST's current attribution guidance](https://archive.stsci.edu/publishing/mission-acknowledgements); Chambers et al. (2016), DOI [10.1088/1538-3881/152/1/14](https://doi.org/10.1088/1538-3881/152/1/14), describes the survey.

## Reproduction

`retrieve.py` contains the single frozen MAST request; `analyze.py` applies the predeclared positional, photometric and frequency tests and fixed permutation seed. Raw rows are not in Git. The response manifest and aggregate analysis are in `evidence/`.
