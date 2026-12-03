# Patch p049 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified ZTF DR24 HATS partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.600°, +44.600°)`, radius `0.08°`. The selection required strict `catflags == 0`, at least 100 good r-band epochs, and median r magnitude from 15.5 to 18.2. The cone contained 2,299 r-band and 679 g-band records; 426 r-band objects met the selection and were searched with the frozen `periods2` method.

For patch `k=49`, the sequential threshold was `log10(FAP) < -11.018575683`. Two stars crossed it. One was rejected because its g-band period did not match. The other passed the local cross-band triage. The cumulative searched count is 23,682; the cumulative Bonferroni threshold is `-10.0`. Machine-readable results are in `evidence/discovery-summary.json`.

## Remaining candidate and limits

`ZTFDR-743203400006823` has an r-band period of 0.881701 d (`log10(FAP) = -24.543`) and a significant g-band period at 1.763313 d, consistent at the double-period harmonic. Live VSX and SIMBAD cone queries found no match. Targeted VizieR queries returned no variable-catalogue match, but one queried table failed and the all-catalogue VizieR inventory did not complete. Gaia DR3 has a positional match at 0.136 arcseconds; its `VarFlag` is `NOT_AVAILABLE`. Pan-STARRS returned only one detection. These checks do not establish novelty or independently validate the period.

The candidate remains `unresolved`, with prior-literature status `insufficiently_checked`. No ATLAS request was made because the all-catalogue novelty search was incomplete. No registration submission was made.

## Reproduction

With the local HATS store available, run:

```sh
uv run --extra studies python studies/2026-12-03-hats-n5-363-p049/reproduce.py
```
