# p224 VizieR all-catalogue novelty recheck

## Question

Does the unresolved HATS candidate `ZTFDR-450206100005618` have a prior catalogue entry within 5 arcseconds? The p224 targeted VizieR checks found a Gaia DR3 counterpart and a row in `J/A+A/705/A247/catalog`, classified there as `nonvar-star`, while the unrestricted all-catalogue query was incomplete. Novelty therefore remains `insufficiently_checked`.

## Target

| ZTF light curve | Gaia DR3 source | J2000 RA | J2000 Dec | ZTF r period (d) |
|---|---:|---:|---:|---:|
| ZTFDR-450206100005618 | 2512942763109603712 | 27.7103577 | +3.9827957 | 0.468794 |

The coordinates, periods, successful VSX/SIMBAD responses, targeted VizieR rows, and failed unrestricted query are recorded in `studies/2026-12-04-hats-n5-4463-p224/`.

## Procedure and decision rule

1. Repeat the unrestricted VizieR 5-arcsecond cone request (`-out.max=3`, `_r`) once against the primary VizieR host and, only if incomplete, once against its Strasbourg mirror, following the committed p157 recheck procedure.
2. Accept a response only if it is a valid VOTABLE with no `QUERY_STATUS=ERROR` or `OVERFLOW`. Record each endpoint, HTTP status, retrieval time, SHA-256, byte count, table identifiers/descriptions and row counts. Do not commit a bulk response body.
3. If the complete response contains a nearby catalogue row, keep novelty `insufficiently_checked` until the relevant table and its scientific meaning are reviewed. If it is complete with no rows and the p224 VSX/SIMBAD requests remain successful with no matches, set `not_found_in_searched_catalogues`. Failed or incomplete retrieval leaves the prior state unchanged.
4. This recheck does not read light curves or send an ATLAS request. Independent-survey follow-up is eligible only after the novelty gate is met.

## Limits

This establishes only what the queried VizieR service returned for this coordinate and retrieval time. It does not establish completeness beyond the queried service or the contents of the returned catalogues.
