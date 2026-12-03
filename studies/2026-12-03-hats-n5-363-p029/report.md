# Patch p029 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (72.100°, +43.200°)` with radius `0.08°`. The local partition supplied 1,473 r-band and 572 g-band records; 302 r-band objects met `catflags == 0` and the patch magnitude selection. All 302 were searched with the frozen `periods2` procedure in 1,284.3 seconds. The sequential patch threshold was `log10(FAP) < -10.419526195575768`; the cumulative searched count is 16,076.

## Outcome

Ten objects crossed the threshold. Eight were rejected by local triage or an exact VSX positional match. Two remain unresolved with matching ZTF g/r periods:

- `ZTFDR-702214300006835`: `P_r = 7.434572 d`, `log10(FAP_r) = -14.618`; `P_g = 7.429484 d`.
- `ZTFDR-702214300009645`: `P_r = 0.121010 d`, `log10(FAP_r) = -14.488`; `P_g = 0.121009 d`.

## External checks and limits

Neither survivor had a VSX match within 15 arcseconds or a SIMBAD match within 15 arcseconds. The first has a VSX variable 47.369 arcseconds away; it is a positional neighbour, not a match. For both survivors, selected VizieR requests included timeouts or backend errors and the unrestricted all-catalogue inventory failed (`complete: false`). Their prior-literature novelty remains `insufficiently_checked`.

Pan-STARRS1 DR2 returned mean-catalogue sources with 70 and 2 detections, respectively; these queries did not recover independent epoch time series or periods. Gaia DR3 identity and isolation were not established. No ATLAS requests were made because novelty and independent-validation prerequisites were not met. These are unresolved candidates, not new or discovered objects.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
