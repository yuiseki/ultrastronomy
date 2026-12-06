# Exploratory TESS Sector 19 common-period diagnostic

## Result

At the fixed 2.634787221335 d period, all three Sector 19 Camera 1 / CCD 2 cutouts show a spatially broad, phase-coherent fitted component after the same five-day local-quadratic detrending. The predeclared exploratory rule passed in all three: outer-to-central 5x5 median amplitude ratios were 1.0001 (p489), 1.0656 (p490), and 1.0013 (p492), while outer-pixel phase resultants were 0.9996, 0.9994, and 0.9921. Each cutout had 1,124 quality-zero cadences across 25.041 days and 96 valid outer pixels.

This supports investigating a shared time-correlated feature in these cutouts and shows that the common peak is not spatially confined to any one target aperture. It does **not** establish its physical cause: residual background structure, scattered light, detector behavior, or another common signal remain possible. Nor does the within-cutout phase coherence test whether phase is identical between separate cutouts. The period was selected after the p489/p492 full-range maxima were known, so this is exploratory and selection-biased; no FAP or calibrated false-positive probability is available.

## Scope and candidate states

The diagnostic read only the three existing TESSCut Sector 19 ZIPs and verified each file against its retrieval-manifest SHA-256. No external request was made and no raw data were added to Git. The analysis used unweighted pixel-level sine/cosine fits at the fixed period after local quadratic detrending; it did not search over periods. Details and per-target aggregates are in `plan.md`, `analyze.py`, and `evidence/common-period-analysis.json`.

The original p489, p490, and p492 candidate records remain unchanged: all three are still scientifically unresolved, and their catalogue novelty remains insufficiently checked. This analysis does not support or reject variability for any one Gaia source, establish source attribution, or clear the ATLAS novelty gate. The result does not replace any earlier candidate-specific follow-up.
