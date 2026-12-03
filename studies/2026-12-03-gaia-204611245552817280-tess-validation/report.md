# TESS follow-up: Gaia DR3 204611245552817280

## Result

The precommitted independent-data rule was not met. The candidate remains `unresolved`; this result neither establishes that the star is constant nor determines its physical class. The ZTF DR24 r-band signal in the originating exploratory patch had period 0.768371 d (`log10(FAP) = -16.936`). The corresponding g-band period is from the same ZTF survey and is not independent evidence.

MAST TESSCut listed sectors 19, 59, 73 and 86. I retrieved a 5×5 SPOC FFI cutout for each and applied the locked central 3×3 aperture, outer-pixel background estimate, `QUALITY == 0` filter, per-sector normalization and quadratic detrending. The requested sky coordinate is recorded in each primary FITS header; in sector 19 the WCS reference pixel is approximately (3, 3), consistent with the planned centered aperture.

Three sectors had at least 100 valid cadences and were searched blindly with the repository's unchanged `periods2.best_period`. Sector 19 had 1,124 cadences and returned 15.811477 d (`log10(FAP) = -131.85`); Sector 59 had 132 and returned 0.633222 d (`log10(FAP) = -0.331`); Sector 73 had 5,546 and returned 21.164794 d (`log10(FAP) = -127.835`). Sector 86 had no valid cadences and was not searched. None of the searched peaks matched the ZTF period or its half/double harmonic within 1%. With three searchable sectors, the per-sector FAP threshold was `log10(FAP) < -2.4771`; the preregistered rule required qualifying matches in at least two sectors, and there were none.

The complete machine-readable measurements, retrieval endpoint, completion time and SHA-256 checksums are in `evidence/tess-validation.json`. Raw TESS cutouts remain outside the repository under the configured data directory.

## Interpretation and limits

This TESS extraction did not independently reproduce the ZTF period under the fixed blind-search criterion. The long best periods in Sectors 19 and 73 and the low-significance Sector 59 peak do not validate the ZTF signal. They may reflect other variability, residual trends or instrumental effects; this study did not characterize them. Sector 86 contributes no usable search result under the fixed cadence rule.

The aperture spans 3×3 TESS pixels and can blend the Gaia neighbour 13.091 arcseconds from the target, reported in the originating p042 study as 2.59 magnitudes fainter in G. No pixel-level source separation or aperture optimization was performed. The result cannot establish catalogue novelty: the originating study's unrestricted VizieR all-catalogue inventory was incomplete, so novelty remains `insufficiently_checked`. No ATLAS request was made.

## Reproduction

After setting `ULTRA_DATA_DIR` to the external data directory and installing the study dependencies, run:

```sh
uv run --extra studies python studies/2026-12-03-gaia-204611245552817280-tess-validation/reproduce.py
```

The script queries MAST TESSCut again and rewrites the evidence summary. The plan was committed as `3f45fa0` before the TESS query and retrieval.
