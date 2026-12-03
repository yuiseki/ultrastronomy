# Patch p025 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.000°, +42.800°)` with radius `0.08°`. The local partition supplied 2,002 r-band and 562 g-band records; 344 r-band objects met `catflags == 0` and the patch magnitude selection. All 344 were searched with the frozen `periods2` procedure in 798.4 seconds. The sequential patch threshold was `log10(FAP) < -10.349471799214385`; the cumulative searched count is 14,841.

## Outcome

Three objects crossed the threshold. Two were rejected during local triage: one had a g-band period mismatch and one had alias and g-band mismatch flags. The remaining object, `ZTFDR-702215400018915`, has `P_r = 1.607100 d`, `log10(FAP_r) = -16.886`, and a matching ZTF g-band period of `1.607102 d` (`harmonic_match = true`). It remains unresolved.

## External checks and limits

Live VSX and SIMBAD cone checks returned no matches. Selected VizieR catalogues also returned no rows where the requests succeeded, but several requests timed out or returned database/VOTable errors. The unrestricted all-catalogue VizieR inventory returned `complete: false`; therefore prior-literature novelty is `insufficiently_checked`.

A Pan-STARRS DR2 positional result has only two detections and does not establish an independent time-series period. Gaia DR3 identity and isolation were not established. No ATLAS request was made because the novelty and independent-validation prerequisites were not met. This object is an unresolved candidate, not a new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
