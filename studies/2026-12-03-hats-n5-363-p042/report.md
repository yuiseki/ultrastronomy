# Patch p042 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (72.300°, +43.800°)` with radius `0.08°`. The cone contained 2,473 r-band and 1,065 g-band records; 600 r-band objects met `catflags == 0` and the magnitude selection. All 600 were searched with the frozen `periods2` procedure in 1,847.04 seconds. The sequential patch threshold was `log10(FAP) < -11.03486899636113`; cumulative searched count is 21,138.

## Outcome

Five objects crossed the threshold. Four were rejected by local or catalogue checks: one is a known VSX variable at 0.026 arcseconds, one lacks a matching g-band period, one is a schedule alias, and one was flagged by a VizieR VSX entry 28.443 arcseconds away; that positional association should be treated cautiously rather than as an exact identification. One candidate remains unresolved:

| ZTF DR24 ID | RA, Dec (deg) | Period (d) | log10(FAP) | g-band period (d) | PS1 DR2 detections |
|---|---:|---:|---:|---:|---:|
| `ZTFDR-702214200016072` | 72.1984253, +43.8194542 | 0.768371 | -16.936 | 0.768372 | 55 |

## External checks and limits

Live VSX and SIMBAD returned no positional matches for the unresolved candidate. Gaia DR3 has a positional source at 0.075 arcseconds, but it is an ordinary catalogue counterpart rather than evidence of a known variable. Pan-STARRS1 DR2 has 55 mean-catalogue detections; this is not an independent period recovery. VizieR selected queries included a database error, and the all-catalogue inventory did not complete. Prior-literature novelty remains `insufficiently_checked`.

No ATLAS request was made. This is an unresolved ZTF variable candidate, not a confirmed new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
