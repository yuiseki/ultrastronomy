# Patch p028 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.700°, +43.200°)` with radius `0.08°`. The local partition supplied 1,366 r-band and 601 g-band records; 303 r-band objects met `catflags == 0` and the patch magnitude selection. All 303 were searched with the frozen `periods2` procedure in 327.3 seconds. The sequential patch threshold was `log10(FAP) < -10.39099865774348`; the cumulative searched count is 15,774.

## Outcome

One object crossed the threshold and passed local alias, blending, and g-band checks: `ZTFDR-702214300008585`, with `P_r = 0.634460 d`, `log10(FAP_r) = -35.87`, and matching `P_g = 0.634467 d`. It remains unresolved.

## External checks and limits

The 60-arcsecond VSX query returned two entries at 51.370 and 54.735 arcseconds; these are positional neighbours, not matches at the candidate position. SIMBAD returned no match within 15 arcseconds. Several selected VizieR requests timed out or returned backend errors, and the unrestricted all-catalogue VizieR inventory failed (`complete: false`), so prior-literature novelty remains `insufficiently_checked`.

Pan-STARRS1 DR2 returned a mean-catalogue source with 78 detections, but this query did not recover an independent epoch time series or period. Gaia DR3 identity and isolation were not established. No ATLAS request was made because novelty and independent-validation prerequisites were not met. This object is an unresolved candidate, not a new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
