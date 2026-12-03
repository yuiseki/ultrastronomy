# Patch p027 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.300°, +43.200°)` with radius `0.08°`. The local partition supplied 1,855 r-band and 584 g-band records; 323 r-band objects met `catflags == 0` and the patch magnitude selection. All 323 were searched with the frozen `periods2` procedure in 915.0 seconds. The sequential patch threshold was `log10(FAP) < -10.387724317832308`; the cumulative searched count is 15,471.

## Outcome

Five objects crossed the threshold. Four were rejected during local triage for alias/schedule or g-band period mismatch. The remaining object, `ZTFDR-702215400029553`, has `P_r = 0.108406 d`, `log10(FAP_r) = -11.942`, and a matching ZTF g-band period of `0.108406 d` (`harmonic_match = true`). It remains unresolved.

## External checks and limits

Live VSX and SIMBAD cone checks returned no matches. Several selected VizieR requests timed out or returned backend errors; the unrestricted all-catalogue VizieR inventory also failed (`complete: false`). Prior-literature novelty is `insufficiently_checked`.

Pan-STARRS1 DR2 returned a mean-catalogue source with 39 detections, but no independent epoch time series or period was recovered. Gaia DR3 identity and isolation were not established. No ATLAS request was made because novelty and independent-validation prerequisites were not met. This object is an unresolved candidate, not a new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
