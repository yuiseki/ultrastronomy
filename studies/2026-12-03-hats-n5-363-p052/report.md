# Patch p052 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified ZTF DR24 HATS partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.800°, +43.800°)`, radius `0.08°`. Selection required strict `catflags == 0`, at least 100 good r-band epochs, and median r magnitude from 15.5 to 18.2. The cone contained 2,385 r-band and 971 g-band records; 570 r-band objects met the selection and were searched with the frozen `periods2` method.

For patch `k=52`, the sequential threshold was `log10(FAP) < -11.196154069`. Thirteen stars crossed it. Local and catalogue triage rejected 11; two remain unresolved. The cumulative searched count is 25,290, with cumulative Bonferroni threshold `-10.0`. Machine-readable results are in `evidence/discovery-summary.json`.

## Outcome and limits

`ZTFDR-702214200019481` has 895 r-band points, period 11.194365 d, and `log10(FAP) = -56.67`. Its g-band period is 11.200364 d (`log10(FAP) = -16.662`), meeting the pre-set cross-band match. The nearest Gaia DR3 source is `204616262074387840` at 0.073 arcsec; Gaia's variability flag is unavailable. The PS1 mean catalogue reports two detections.

`ZTFDR-702214200014820` has 895 r-band points, period 0.773554 d, and `log10(FAP) = -23.808`. Its g-band period is 0.773536 d (`log10(FAP) = -16.232`), also meeting the cross-band match. The nearest Gaia DR3 source is `204621111089336704` at 0.134 arcsec; Gaia's variability flag is unavailable. The PS1 mean catalogue reports one detection.

For both objects, the live VSX and SIMBAD cone searches and the targeted variability catalogue searches returned no counterpart. One targeted VizieR table returned a query error, and the unrestricted 5-arcsecond VizieR inventory did not complete. Therefore prior-literature status remains `insufficiently_checked`; neither object is described as new or discovered. No independent non-ZTF time-series validation was obtained, and no ATLAS request was made while the novelty inventory was incomplete. Both remain unresolved candidates.

## Reproduction

With the local HATS store available, run:

```sh
uv run --extra studies python studies/2026-12-03-hats-n5-363-p052/reproduce.py
```
