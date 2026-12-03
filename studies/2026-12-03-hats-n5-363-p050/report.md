# Patch p050 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified ZTF DR24 HATS partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.400°, +44.000°)`, radius `0.08°`. The selection required strict `catflags == 0`, at least 100 good r-band epochs, and median r magnitude from 15.5 to 18.2. The cone contained 2,191 r-band and 670 g-band records; 429 r-band objects met the selection and were searched with the frozen `periods2` method.

For patch `k=50`, the sequential threshold was `log10(FAP) < -11.038997473`. Six stars crossed it. Four ZTF light curves matched objects listed in live VSX; one additional flag failed the g-band period match. One candidate passed local triage. The cumulative searched count is 24,111; the cumulative Bonferroni threshold is `-10.0`. Machine-readable results are in `evidence/discovery-summary.json`.

## Remaining candidate and limits

`ZTFDR-702215100008543` (Gaia DR3 source `204801327921150336`) has an r-band period of 0.698198 d (`log10(FAP) = -46.378`) and a matching g-band period of 0.698195 d. Live VSX and SIMBAD cone queries found no match. Targeted VizieR queries returned no variability-catalogue match, but one queried table failed and the unrestricted all-catalogue VizieR inventory did not complete. Gaia DR3 reports `VarFlag=NOT_AVAILABLE`; Pan-STARRS returned only one detection. The available checks do not establish novelty or independently validate the period.

The candidate remains `unresolved`, with prior-literature status `insufficiently_checked`. No ATLAS request was made because the all-catalogue novelty search was incomplete. No registration submission was made.

## Reproduction

With the local HATS store available, run:

```sh
uv run --extra studies python studies/2026-12-03-hats-n5-363-p050/reproduce.py
```
