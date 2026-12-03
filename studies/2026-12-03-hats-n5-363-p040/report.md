# Patch p040 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.500°, +43.800°)` with radius `0.08°`. The local partition supplied 1,631 r-band and 538 g-band records; 329 r-band objects met `catflags == 0` and the patch magnitude selection. All 329 were searched with the frozen `periods2` procedure in 559.0 seconds. The sequential patch threshold was `log10(FAP) < -10.732039745997673`; the cumulative searched count is 20,205.

## Outcome

Three objects crossed the threshold; two were rejected by local triage. `ZTFDR-702215100013315` has `P_r = 0.644564 d`, `log10(FAP_r) = -25.444`, and matching `P_g = 0.644542 d`; it remains unresolved.

## External checks and limits

Live VSX and SIMBAD returned no positional matches. Selected VizieR requests included timeouts or backend errors, and the unrestricted all-catalogue inventory did not complete (`complete: false`). Prior-literature novelty remains `insufficiently_checked`.

Pan-STARRS1 DR2 returned a mean-catalogue source with one detection and no independent time series. Gaia DR3 identity and isolation were not established. No ATLAS request was made because novelty and independent-validation prerequisites were not met. This is an unresolved candidate, not a new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
