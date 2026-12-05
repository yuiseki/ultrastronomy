# TESS independent periodicity check: Gaia DR3 2828937044813337216

**Status:** exploratory independent validation; no discovery, novelty, or classification claim. The retrieval plan and target-specific acceptance rule were committed before opening pixel flux values.

## Data and fixed procedure

MAST TESSCut returned SPOC FFI pixel cutouts for sectors 56 and 83 (camera 1, CCD 2), each 11×11 pixels at 200-second cadence. The target maps to pixel (5.1595, 5.9516) in sector 56 and (5.8710, 5.7888) in sector 83, within the planned central 3×3 aperture. The product queries, retrieval timestamps, byte counts, file names, and SHA-256 hashes are in `evidence/retrieval.json`; products are kept outside Git. This follows the STScI [TESSCut documentation](https://mast.stsci.edu/tesscut/docs/getting_started.html), which describes cutouts from TESS full-frame images.

For each cadence, the fixed extraction sums the central 3×3 pixels and subtracts nine times the median of the outermost border. It keeps finite rows with `QUALITY == 0`, positive flux, and positive estimated uncertainty; it applies no detrending or data-driven aperture selection. The existing `periods2` implementation was not modified. Each sector is searched separately, then the two sectors are combined as a consistency check. The acceptance rule remains the committed plan: each sector needs at least 50 retained points, five cycles of the ZTF period, and blind recovery of 1.623919 d or its half/double within 1%, with nominal `log10(FAP) < -3`.

Reproduce under the repository's resource cap with study dependencies installed:

```bash
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run --extra studies python studies/2026-12-05-gaia-2828937044813337216-tess-validation/reproduce.py --data-dir /home/yuiseki/Workspaces/data/ultrastronomy/tess/gaia-dr3-2828937044813337216
```

The script writes `evidence/tess-period-results.json` and `evidence/sector-phase-folded.png`. The FITS pixel products are not committed. The result JSON plus retrieval record identifies exactly which products and extraction summaries were used.

## Results

| TESS sector | Retained points | Baseline | Cycles at 1.623919 d | Strongest period | `log10(FAP)` | Match |
|---|---:|---:|---:|---:|---:|---|
| 56 | 3,492 | 27.872 d | 17.164 | 17.289899 d | -6.250 | none |
| 83 | 10,462 | 24.935 d | 15.355 | 1.635142 d | -187.690 | exact (within 1%) |
| Combined | 13,954 | — | — | 88.360034 d | -71.982 | not a sector-level acceptance test |

Both sectors meet the point-count and baseline requirements. Sector 83 independently recovers a period within 0.70% of the ZTF period and meets the plan's nominal FAP cutoff. Sector 56 does not recover the fixed signal; its strongest peak is 17.289899 d. The combined strongest peak is 88.360034 d and does not resolve the disagreement between sectors. Because both sectors were required to pass, **the preregistered independent-support criterion is not met**. The candidate remains `unresolved`; its earlier ZTF state and the ATLAS queue were not changed.

Sector 56 has a materially weaker extraction: 7,212/11,775 rows are rejected for nonpositive extracted flux, 1,071 for nonzero quality, and its median estimated relative flux error is 5.61. Sector 83 rejects only 43/10,505 rows for quality and has median relative flux error 0.073. The sector-56 17.29-day peak therefore cannot be interpreted as a second astrophysical period from this analysis. This fixed extraction did not diagnose why the sector-56 flux/background differs; no aperture, mask, detrending, or threshold was changed after seeing the result.

The sector-83 nominal FAP is an output of the existing white-noise formula, not an empirical probability calibration. TESS provides repeatable positional photometry here in one sector only; this check does not establish source class, catalogue novelty, external registration, or a discovery. The ZTF candidate's prior Gaia-neighbour check and TIC contamination metadata are documented in the plan and `evidence/product-metadata.json`; they do not replace pixel-level source attribution.

## Next bounded check

Keep the acceptance rule and `periods2` frozen. If pursuing this object, first investigate sector 56's large negative-background-subtracted fraction and uncertainty using the already retrieved cutout, with a separately committed diagnostic plan that does not optimize apertures against the desired period. A result that depends on a changed extraction must be reported as a distinct analysis. No additional TESS sectors or broad survey downloads are justified by this result alone.
