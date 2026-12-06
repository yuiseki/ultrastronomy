# Independent TESS follow-up of p670 survivor

This study tested independent recovery of the fixed ZTF DR24 signal for `ZTFDR-524208400004042` and spatial localization at Gaia DR3 `3913188786930520064`. It followed the plan committed before the MAST requests.

## Coverage and data

The single MAST sector-availability request returned five sectors. The preregistered earliest/latest rule selected Sectors 22 and 72. One 11×11-pixel cutout was retrieved for each; both requests returned HTTP 200 and FITS-only ZIPs. The raw cutouts remain outside Git at the paths recorded in [`evidence/retrieval.json`](evidence/retrieval.json). Their response sizes were 3,145,220 and 26,646,020 bytes, with SHA-256 values recorded in that file.

## Locked analysis results

| Sector | Quality-zero / usable aperture cadences | Baseline | Best period | Descriptive log10 FAP | Spatial ratio (central 5×5 / outer median) | Period screen |
|---|---:|---:|---:|---:|---:|---|
| 22 | 1,102 / 1,102 | 27.13 d | 16.904858 d | −54.056 | 0.979 | Fail |
| 72 | 8,017 / 8,017 | 23.28 d | 12.253897 d | −300 (reported floor) | 0.999 | Fail |

Neither sector recovered 5.787146 d or its half/double within 1%. The amplitude centroids were close to the Gaia target pixel (0.051 px and 0.512 px), but the preregistered concentration ratio was below 2.0 in both sectors. The spatial screen therefore failed in both sectors. Full period and localization metrics are in [`evidence/analysis.json`](evidence/analysis.json). TESS `periods2` FAP values are descriptive and not calibrated for these data.

## Conditional sensitivity injection

Because both period screens failed and the local HATS r series was available, the preregistered single-phase injection was performed. The fixed-period linear-trend-plus-sinusoid fit to 419 clean HATS r epochs gave a semi-amplitude of 0.026124 mag. A sinusoid at 5.787146 d and phase 0.37 rad was added without TESS pixel dilution to each sector's detrended aperture residuals at its actual valid timestamps. `periods2` returned the same nonmatching best periods in both sectors; neither injection was recovered within 1%.

This one-phase, undiluted test indicates that these particular sector time series and the frozen search did not recover the injected signal under the tested conditions. It does not establish that the real source is constant: phase sensitivity, dilution, crowding, and instrumental systematics were not characterized.

## Interpretation and state

The TESS data do not independently support the ZTF period under the preregistered criteria. Since the sensitivity test is limited to one phase and the spatial concentration criterion also failed, the outcome is **inconclusive**, not a rejection of the ZTF signal. The candidate remains scientifically **unresolved**. Novelty remains **`insufficiently_checked`**; the VSX response parse failure, SIMBAD timeout, incomplete VizieR coverage, and absence of literature review remain. External registration is still **`not_submitted`**. No ATLAS request or catalogue submission was made.

## Reproduction and data terms

The committed retrieval, analysis and conditional injection scripts are `retrieve.py`, `analyze.py` and `injection.py`. Re-run only with the existing raw files and the resource scope in `AGENTS.md`; `retrieve.py` refuses to repeat a retrieval once its evidence file exists. Cite TESS/MAST and attribute Gaia DR3 data to ESA/Gaia DPAC under the published Gaia DR3 terms.
