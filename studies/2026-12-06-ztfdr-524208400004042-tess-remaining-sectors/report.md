# Exploratory TESS follow-up: remaining p670 sectors

## Retrieval

Using the three sectors already listed in the prior MAST availability response but not analyzed there, this study made one 11×11-pixel TESSCut request each for Sectors 45, 46 and 49. All returned HTTP 200 FITS-only ZIPs and were saved outside Git. Response sizes were 8,620,100, 9,256,580 and 9,302,660 bytes, respectively. Request timestamps, parameters and SHA-256 digests are in [`evidence/retrieval.json`](evidence/retrieval.json); raw cutouts are under `$ULTRA_DATA_DIR/tesscut/p670-remaining-sectors/`.

## Frozen analysis

The unchanged `periods2.best_period` search on quality-zero positive 3×3 aperture photometry gave:

| Sector | Valid cadences | Baseline (d) | Best period (d) | Descriptive log10 FAP | Centroid distance (px) | Central/outer amplitude ratio | Period / localization screens |
|---|---:|---:|---:|---:|---:|---:|---|
| 45 | 3,310 | 25.079 | 42.934118 | −236.368 | 0.371 | 1.0015 | fail / fail |
| 46 | 3,436 | 27.107 | 44.849051 | −245.175 | 0.440 | 0.9982 | fail / fail |
| 49 | 2,792 | 24.931 | 15.752670 | −222.817 | 1.197 | 0.9986 | fail / fail |

None recovered 5.787146 d, its half, or its double within 1%. Centroids were within 1.5 pixels, but the pixel amplitude ratios were approximately 1 in every sector and did not meet the fixed localization threshold of 2.0. The TESS `periods2` FAPs are descriptive only and are not calibrated for these data; periods longer than the observing baseline are especially difficult to interpret.

The preregistered single-phase, undiluted injection used the fixed 0.37-rad phase and HATS r semi-amplitude 0.0261236 mag from 419 clean epochs. It was not recovered within 1% in any sector; the unchanged search returned 13.079162 d in S45, 13.988933 d in S46, and 15.752670 d in S49. This one phase does not establish sensitivity or constancy.

## Interpretation and status

The additional TESS data do not independently support the ZTF period under the frozen criteria. Their period peaks are also not spatially concentrated at the Gaia target pixel. Since all three single-phase injections failed, the result remains **inconclusive**, not a rejection of the ZTF signal. The candidate stays scientifically **unresolved**. Novelty remains **`insufficiently_checked`** because the VSX response did not parse, SIMBAD timed out, unrestricted VizieR is incomplete, and the targeted literature query set was not exhaustive. External registration remains **`not_submitted`**; no ATLAS request or catalogue submission was made. These results lower the priority of further expensive TESS follow-up unless a new sensitivity strategy is preregistered.

This was an exploratory continuation planned after the S22/S72 results were known. It is not a blind confirmation or a discovery claim. The previous TESS study is unchanged. All arrays and raw cutouts remain outside Git; only retrieval metadata, checksums and aggregate measurements are committed. Cite TESS/MAST and Gaia DR3 attribution to ESA/Gaia DPAC.
