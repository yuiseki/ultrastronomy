# VizieR inventory retry: incomplete

## What was queried

This exploratory retry tested whether the less verbose VizieR `-meta` mode could complete catalogue inventories for six candidates whose VSX and SIMBAD checks had already run. The original full-metadata request for the first candidate had transferred 429,716 bytes before an incomplete read; the next request was interrupted. The original attempt is preserved at `../2026-12-04-vizier-candidate-inventory/evidence/vizier-inventory.json` and in this study's `evidence/prior-attempt.json`.

The retry used one VizieR mirror, `vizier.cfa.harvard.edu`, the same J2000 five-arcsecond cones, and sequential requests. VizieR's [ASU parameter documentation](https://vizier.cfa.harvard.edu/vizier/vizHelp/args.htx) defines `-meta` as a metadata display and `-meta.max` as the maximum number of catalogues returned. The script requested an unlimited catalogue count, retained each failed attempt in the evidence, and was run under the repository's memory and CPU limits.

## Results

The compact metadata response timed out on all three attempts for each of the first four targets:

| ZTF DR24 object | Gaia DR3 source | Metadata inventory | Outcome |
|---|---:|---|---|
| `ZTFDR-702214200019481` | `204616262074387840` | incomplete | 3 read timeouts |
| `ZTFDR-702214200014820` | `204621111089336704` | incomplete | 3 read timeouts |
| `ZTFDR-702215100020399` | `204697213614757376` | incomplete | 3 read timeouts |
| `ZTFDR-702215100019016` | `204697080473927168` | incomplete | 3 read timeouts |
| `ZTFDR-702215100032110` | `204790912623927296` | incomplete | Request interrupted at the work-budget limit; no complete response |
| `ZTFDR-702215100018803` | `204744526976104192` | not attempted | Work-budget limit reached |

The process ended with exit code 130 while reading the fifth target's response. The four completed failure records are in `evidence/vizier-inventory.json`; the interrupted fifth request is described in `evidence/interrupted-request.json`. No complete catalogue inventory was obtained, and the named-table stage never began.

## Interpretation and limits

All six candidates remain `insufficiently_checked` for novelty. This study does not support an absence claim, does not change their scientific support states, and does not justify an ATLAS request. VSX and SIMBAD outcomes remain those in the source patch studies.

Four repeated timeouts show that this retry method did not complete on this mirror within the available work budget. They do not establish why the service was slow, nor whether another mirror or access method would work. The retry was designed after the original requests had been observed, so its results are exploratory rather than a blind preregistered novelty assessment.
