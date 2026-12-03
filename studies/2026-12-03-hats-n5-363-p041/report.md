# Patch p041 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (70.300°, +42.800°)` with radius `0.08°`. It contained 1,710 r-band and 570 g-band records; 333 r-band objects met `catflags == 0` and the magnitude selection. All 333 were searched with the frozen `periods2` procedure in 1,872.18 seconds. The sequential patch threshold was `log10(FAP) < -10.758477380623956`; cumulative searched count is 20,538.

## Outcome

Nine objects crossed the threshold. Five were rejected locally: one due to a missing or mismatched g-band period and four with alias and/or g-band concerns. Four remain unresolved. Their r-band periods and FAPs are:

| ZTF DR24 ID | RA, Dec (deg) | Period (d) | log10(FAP) | g-band period (d) | PS1 DR2 detections |
|---|---:|---:|---:|---:|---:|
| `ZTFDR-702215300018427` | 70.3016205, +42.8556747 | 0.120760 | -57.166 | 0.120761 | 2 |
| `ZTFDR-702215300021794` | 70.3123169, +42.7555008 | 4.056161 | -30.289 | 4.056167 | 2 |
| `ZTFDR-702215300034959` | 70.3050995, +42.7609253 | 11.853269 | -19.847 | 11.836293 | 79 |
| `ZTFDR-702215400018120` | 70.3961411, +42.8255768 | 0.764954 | -16.903 | 0.764955 | 59 |

## External checks and limits

Live VSX returned a source 50.472 arcseconds from the first candidate; this is a positional neighbor, not an exact identification. SIMBAD matched the third candidate to Gaia DR3 source `204452331762794880` at 0.024 arcseconds, confirming a catalogued stellar counterpart but not a previously reported variable period. The other candidates had no SIMBAD positional match within 15 arcseconds. Selected VizieR queries timed out or returned backend errors, and the all-catalogue inventories did not complete for any survivor. Prior-literature novelty therefore remains `insufficiently_checked`.

PS1 DR2 provides mean-catalogue detections only; no independent period recovery was obtained. No ATLAS request was made. These are unresolved ZTF variable candidates, not confirmed new or discovered objects.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
