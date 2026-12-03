# Patch p045 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (72.000°, +44.400°)` with radius `0.08°`. It contained 1,548 r-band and 520 g-band records; 313 r-band objects met `catflags == 0` and the magnitude selection. All 313 were searched with the frozen `periods2` procedure in 1,413.50 seconds. The sequential patch threshold was `log10(FAP) < -10.811514683003367`; cumulative searched count is 22,439.

## Outcome

Eight objects crossed the threshold. Seven were rejected: two matched VSX entries, three had schedule-alias concerns, and three had g-band mismatch concerns (categories overlap). One candidate remains unresolved:

| ZTF DR24 ID | RA, Dec (deg) | Period (d) | log10(FAP) | g-band period (d) | g-band log10(FAP) | PS1 DR2 detections |
|---|---:|---:|---:|---:|---:|---:|
| `ZTFDR-743203400033422` | 71.9642487, +44.3536644 | 0.698681 | -19.840 | 0.698735 | -11.727 | 64 |

## External checks and limits

Live VSX and SIMBAD returned no positional matches. Gaia DR3 source `204839570309612288` is positionally coincident within 0.127 arcseconds. Pan-STARRS1 DR2 lists 64 mean-catalogue detections, but no independent period recovery was obtained. A selected VizieR query returned a database error and the all-catalogue inventory did not complete. Prior-literature novelty remains `insufficiently_checked`.

No ATLAS request was made. This is an unresolved ZTF variable candidate, not a confirmed new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
