# Patch p044 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (72.000°, +44.100°)` with radius `0.08°`. It contained 2,776 r-band and 976 g-band records; 582 r-band objects met `catflags == 0` and the magnitude selection. All 582 were searched with the frozen `periods2` procedure in 3,084.60 seconds. The sequential patch threshold was `log10(FAP) < -11.06158817491142`; cumulative searched count is 22,126.

## Outcome

Eight objects crossed the threshold. Seven were rejected: three matched prior VSX entries, and four had g-band period mismatch and/or schedule-alias concerns. One candidate remains unresolved:

| ZTF DR24 ID | RA, Dec (deg) | Period (d) | log10(FAP) | g-band period (d) | PS1 DR2 detections |
|---|---:|---:|---:|---:|---:|
| `ZTFDR-702214200006107` | 71.9625320, +44.0911713 | 6.011056 | -11.225 | 6.009850 | 60 |

## External checks and limits

VSX returned a Gaia DR3 variable 55.458 arcseconds away; this is a positional neighbor, not an identification of the candidate. SIMBAD returned no match within 15 arcseconds. Gaia DR3 source `204812593616086272` is positionally coincident within 0.082 arcseconds. The matching g-band period has `log10(FAP) = -1.239`, so its period agreement is supportive but comparatively weak. PS1 DR2 lists 60 mean-catalogue detections but provides no independent period recovery here. A selected VizieR query returned a database error and the all-catalogue inventory did not complete. Prior-literature novelty remains `insufficiently_checked`.

No ATLAS request was made. This is an unresolved ZTF variable candidate, not a confirmed new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
