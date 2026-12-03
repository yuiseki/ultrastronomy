# Patch p053 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified ZTF DR24 HATS partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.000°, +43.600°)`, radius `0.08°`. Selection required strict `catflags == 0`, at least 100 good r-band epochs, and median r magnitude from 15.5 to 18.2. The cone contained 1,699 r-band and 419 g-band records; 298 r-band objects met the selection and were searched with the frozen `periods2` method.

For patch `k=53`, the sequential threshold was `log10(FAP) < -10.930885894`. Six stars crossed it. Local and catalogue triage rejected three; three remain unresolved. The cumulative searched count is 25,588, with cumulative Bonferroni threshold `-10.0`. Machine-readable results are in `evidence/discovery-summary.json`.

## Outcome and limits

`ZTFDR-702215100020399` has 899 r-band points, period 0.132115 d, and `log10(FAP) = -52.466`. Its g-band period is 0.132113 d (`log10(FAP) = -25.673`), meeting the pre-set cross-band match. Gaia DR3 source `204697213614757376` is 0.082 arcsec away; its variability flag is unavailable. PS1 reports 34 detections.

`ZTFDR-702215100019016` has 898 r-band points, period 0.475293 d, and `log10(FAP) = -30.634`. Its g-band period is 0.475300 d (`log10(FAP) = -8.651`), also meeting the cross-band match. Gaia DR3 source `204697080473927168` is 0.082 arcsec away; its variability flag is unavailable. PS1 reports one detection.

`ZTFDR-702215100032110` has 897 r-band points, period 3.188404 d, and `log10(FAP) = -12.812`. Its g-band period is 3.188615 d (`log10(FAP) = -3.027`), meeting the cross-band match. SIMBAD identifies a stellar source as Gaia DR3 `204790912623927296` within 0.005 arcsec; the targeted variable-star catalogues returned no entry, but this does not establish that the variability is previously unreported. Gaia's variability flag is unavailable, and PS1 reports one detection.

For all three objects, the unrestricted 5-arcsecond VizieR inventory did not complete; one targeted VizieR table also returned a query error. The two without SIMBAD counterparts had no live VSX/SIMBAD matches; the third is already identified as a star in SIMBAD. Prior-literature status therefore remains `insufficiently_checked`. No independent non-ZTF time-series validation was obtained, and no ATLAS request was made while the novelty inventory was incomplete. These are unresolved variability candidates, not confirmed discoveries.

## Reproduction

With the local HATS store available, run:

```sh
uv run --extra studies python studies/2026-12-03-hats-n5-363-p053/reproduce.py
```
