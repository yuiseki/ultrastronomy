# Patch p024 result: ZTF DR24 HATS Npix 363

## Scope and method

This search used the local, MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.000°, +43.000°)` with radius `0.08°`. It contained 1,735 r-band and 481 g-band source records; 316 r-band objects met the selection.

The sequential patch-24 threshold was `log10(FAP) < -10.29606083902446`. All 316 objects were searched in 739.3 seconds.

## Outcome

Three objects crossed the threshold. Two match existing VSX entries within 0.1 arcsec and were rejected as already catalogued. The third, `ZTFDR-702215400012708`, has `P = 0.734012 d` and `log10(FAP) = -13.832`; its ZTF g-band period is `0.734013 d`. It remains unresolved.

## Novelty and parser correction

The live VSX and SIMBAD checks found no match for the unresolved object. The all-catalogue VizieR query did not complete, and the selected VizieR catalogue requests returned backend database errors or timed out. The returned error responses used an HTTP 200 status and began with VOTable attachment headers. The original TSV parser treated two such header lines as catalogue rows, falsely labelling this object as previously catalogued.

The response parser was corrected to record these as failed requests. The patch was then regenerated offline from the cached responses and the already completed period checkpoint; no new survey data was read and no catalogue request was repeated. With the false matches removed, the object is `insufficiently_checked`, not a novelty claim. Gaia catalogue requests also timed out, so its Gaia DR3 identity is not yet established. No independent-survey request was made.

The cached responses and parsed result are in `evidence/external-cache.json` and `evidence/discovery-summary.json`. An all-catalogue retry and identity check are needed before prioritizing follow-up.
