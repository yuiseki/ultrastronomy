# Patch p043 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (70.000°, +43.000°)` with radius `0.08°`. It contained 2,058 r-band and 698 g-band records; 406 r-band objects met `catflags == 0` and the magnitude selection. All 406 were searched with the frozen `periods2` procedure in 1,256.98 seconds. The sequential patch threshold was `log10(FAP) < -10.885447165642967`; cumulative searched count is 21,544.

## Outcome

Seven objects crossed the threshold. Six were rejected: two were matched to VSX variability records, three had schedule-alias and/or g-band period concerns, and one was flagged as an alias. One candidate remains unresolved:

| ZTF DR24 ID | RA, Dec (deg) | Period (d) | log10(FAP) | g-band period (d) | PS1 DR2 detections |
|---|---:|---:|---:|---:|---:|
| `ZTFDR-702215300013630` | 70.0173035, +42.9879189 | 0.777927 | -19.116 | 0.777928 | 71 |

## External checks and limits

Live VSX and SIMBAD returned no positional matches. Gaia DR3 source `204651996201637760` is positionally coincident within 0.032 arcseconds, providing a stellar counterpart. Pan-STARRS1 DR2 lists 71 mean-catalogue detections, but no independent period recovery was obtained. A selected VizieR query returned a database error and the all-catalogue inventory did not complete. Prior-literature novelty therefore remains `insufficiently_checked`.

No ATLAS request was made. This is an unresolved ZTF variable candidate, not a confirmed new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
