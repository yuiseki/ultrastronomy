# Patch p026 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (70.900°, +43.200°)` with radius `0.08°`. The local partition supplied 1,753 r-band and 509 g-band records; 307 r-band objects met `catflags == 0` and the patch magnitude selection. All 307 were searched with the frozen `periods2` procedure in 838.7 seconds. The sequential patch threshold was `log10(FAP) < -10.333475487606991`; the cumulative searched count is 15,148.

## Outcome

Two objects crossed the threshold. One was rejected during local triage for alias/schedule and g-band period mismatch. The remaining object, `ZTFDR-702215400008413`, has `P_r = 4.507936 d`, `log10(FAP_r) = -45.175`, and a matching ZTF g-band period of `4.507943 d` (`harmonic_match = true`). It remains unresolved.

## External checks and limits

Live VSX and SIMBAD cone checks returned no matches. Selected VizieR catalogues returned no rows where requests succeeded, but several catalogue requests timed out or returned database errors. The unrestricted all-catalogue VizieR inventory returned `complete: false`; prior-literature novelty is therefore `insufficiently_checked`.

Pan-STARRS1 DR2 returned a mean-catalogue source with 58 detections, but this query did not recover an independent epoch time series or period. Gaia DR3 identity and isolation were not established. No ATLAS request was made because novelty and independent-validation prerequisites were not met. This object is an unresolved candidate, not a new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
