# Patch p031 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (70.100°, +43.400°)` with radius `0.08°`. The local partition supplied 1,855 r-band and 640 g-band records; 419 r-band objects met `catflags == 0` and the patch magnitude selection. All 419 were searched with the frozen `periods2` procedure in 841.4 seconds. The sequential patch threshold was `log10(FAP) < -10.618725695120474`; the cumulative searched count is 16,927.

## Outcome

Three objects crossed the threshold. Two were rejected during local triage. The remaining object, `ZTFDR-702215200041126`, has `P_r = 0.139266 d`, `log10(FAP_r) = -46.160`, and a matching ZTF g-band period of `0.139265 d`. It remains unresolved.

## External checks and limits

Live VSX and SIMBAD checks returned no positional matches. Several selected VizieR requests timed out or returned backend errors; the unrestricted all-catalogue inventory did not complete (`complete: false`). Prior-literature novelty is `insufficiently_checked`.

Pan-STARRS1 DR2 returned a mean-catalogue source with 64 detections, but the query did not recover an independent epoch time series or period. Gaia DR3 identity and isolation were not established. No ATLAS request was made because novelty and independent-validation prerequisites were not met. This object is an unresolved candidate, not a new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
