# Patch p033 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.500°, +43.400°)` with radius `0.08°`. The local partition supplied 1,862 r-band and 563 g-band records; 329 r-band objects met `catflags == 0` and the patch magnitude selection. All 329 were searched with the frozen `periods2` procedure in 524.0 seconds. The sequential patch threshold was `log10(FAP) < -10.567188754870116`; the cumulative searched count is 17,544.

## Outcome

Five objects crossed the threshold. Four were rejected by local triage. The remaining object, `ZTFDR-702215100024244`, has `P_r = 1.660761 d`, `log10(FAP_r) = -11.314`, and matching `P_g = 1.660723 d`. It remains unresolved.

## External checks and limits

Live VSX and SIMBAD checks returned no positional match. Selected VizieR requests included timeouts or backend errors, and the unrestricted all-catalogue inventory did not complete (`complete: false`). Prior-literature novelty is `insufficiently_checked`.

Pan-STARRS1 DR2 returned a mean-catalogue source with one detection, which cannot establish an independent time-series period. Gaia DR3 identity and isolation were not established. No ATLAS request was made because novelty and independent-validation prerequisites were not met. This object is an unresolved candidate, not a new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
