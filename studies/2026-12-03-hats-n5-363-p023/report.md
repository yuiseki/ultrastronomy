# Patch p023 result: ZTF DR24 HATS Npix 363

## Scope and method

This search used the local, MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.000°, +44.000°)` with radius `0.08°`. The cone contained 1,727 r-band and 400 g-band source records; 300 r-band objects met the selection.

The sequential patch-23 threshold was `log10(FAP) < -10.219060332448862`. All 300 objects were searched in 824.4 seconds.

## Outcome

Six objects crossed the threshold. Two were matched to live VSX entries within 0.1 arcsec and rejected as already catalogued. Four were rejected by the local alias and/or g-band period agreement checks. No object remained unresolved; no all-catalogue VizieR search or independent-survey follow-up was warranted for this patch. The exact per-object results are in `candidates.json` and `evidence/discovery-summary.json`.

This patch produced no unknown-object candidate and makes no discovery claim.
