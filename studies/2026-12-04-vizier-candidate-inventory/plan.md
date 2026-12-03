# Plan: complete VizieR novelty inventories for six ZTF candidates

- **Written before candidate-specific queries:** 2026-12-04.
- **Purpose:** Resolve the open VizieR all-catalogue novelty checks for six unresolved, high-priority candidates from patches p052–p054. Earlier patch runs completed VSX and SIMBAD checks but their unrestricted VizieR inventories did not complete. This study does not re-evaluate the ZTF periods and cannot promote scientific support.
- **Mirror:** `vizier.cfa.harvard.edu`, fixed for the entire study. On 2026-12-04 the VOTable metadata endpoint returned HTTP 200; the CDS host still returned HTTP 404. Earlier named-table requests to CfA worked, while its unrestricted row-heavy responses were cut off. The split metadata/index then named-table method is intended to reduce response size.
- **Data service:** VizieR ASU VOTable endpoint `https://vizier.cfa.harvard.edu/viz-bin/votable`.
- **Targets and fixed positions:** Gaia DR3 source positions at epoch 2016.0 and proper motions were taken from the already-recorded `I/355/gaiadr3` matches in each patch's `discovery-summary.json`. Positions below are propagated linearly to epoch 2000.0 using Gaia `pmRA` (= μα cos δ) and `pmDE`; queries use a 5 arcsecond cone and equinox J2000. The exact Gaia source id is the object identity.

| ZTF DR24 r id | Gaia DR3 source id | RA J2000 (deg) | Dec J2000 (deg) | Prior local period (d) |
|---|---:|---:|---:|---:|
| `ZTFDR-702214200019481` | `204616262074387840` | 71.81675619 | +43.72944265 | 11.194365 |
| `ZTFDR-702214200014820` | `204621111089336704` | 71.78515928 | +43.85428498 | 0.773554 |
| `ZTFDR-702215100020399` | `204697213614757376` | 70.90312531 | +43.58093664 | 0.132115 |
| `ZTFDR-702215100019016` | `204697080473927168` | 71.03229710 | +43.62390124 | 0.475300 |
| `ZTFDR-702215100032110` | `204790912623927296` | 71.04854426 | +43.64537486 | 3.188404 |
| `ZTFDR-702215100018803` | `204744526976104192` | 70.49937665 | +43.62502286 | 0.909559 |

## Query sequence

1. For each target, issue `-meta=all` with the 5 arcsecond positional constraint and `-meta.max=unlimited`. The VizieR ASU documentation defines `-meta` as describing the tables involved without executing their row query. Record the complete VOTable and every returned catalogue/table identifier. This is the catalogue inventory stage, not a result search.
2. On the same mirror, query every listed table individually using `-source=<table>`, the same positional constraint, `-out.all`, `-out.add=_r`, and `-out.max=unlimited`. No table is skipped based on keywords. This captures rows from literature tables as well as catalogues with obvious variability metadata.
3. Requests are sequential, with a one-second pause. Each request has a 60-second socket timeout and at most three attempts, with 10 seconds between attempts. The script writes resumable progress after every response. Raw VOTables are retained outside the repository under `~/.cache/ultrastronomy/vizier-candidate-inventory-2026-12-04/`; only a compact index, response hashes, table metadata, and relevant row evidence may be committed.

## Completion and attribution

An object's VizieR component is complete only when its metadata response is HTTP 200, parses as a closed VOTable with no `QUERY_STATUS=ERROR/OVERFLOW` or failure `INFO`, includes `I/355/gaiadr3`, and yields the exact Gaia source id when that named table is queried; and when every listed table has a complete HTTP 200 VOTable response with no query error/overflow. A failure leaves that object `insufficiently_checked`, regardless of partial results. Completion for one object does not imply completion for the others.

For row attribution, a Gaia `Source`/`Gaia` identifier takes precedence. Otherwise a row inside the cone belongs to the target only when it is no farther from the query position than the nearest non-target Gaia DR3 source in the cone; ambiguous rows are reported conservatively. The report inspects rows in every literature (`J/`) table and tables whose catalogue, table, or column metadata concern variability, periods, light curves, amplitude, or variable classification.

Novelty labels follow the existing workflow: a reported period or variable classification in a paper table is `prior_period_or_paper`; only an automated variable flag/class is `prior_automated_classification`; a completed inventory with neither is `not_found_in_searched_catalogues`; any incomplete inventory is `insufficiently_checked`. Existing live VSX and SIMBAD outcomes remain as recorded in the source patches and are not silently refreshed here.

No ATLAS task is submitted in this study. ATLAS follow-up for a candidate is considered only after its novelty checks are complete. Existing candidate science states remain unchanged; novelty and independent support are separate axes.

## Outputs

- `reproduce.py`: sequential inventory and named-table query; safe to resume.
- `evidence/vizier-inventory.json`: per-object completion, table list, per-table response status/hash/schema, and rows needing variability/literature review.
- `report.md`: outcomes and limitations after the evidence has been reviewed.
