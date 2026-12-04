# p157 VizieR all-catalogue recheck

## Question

Can the six unresolved objects from `studies/2026-12-04-hats-n5-363-p157/` pass the project's required 5-arcsecond unrestricted VizieR catalogue check? The original queries timed out. Until this check completes, their novelty remains `insufficiently_checked`, and no ATLAS task may be sent.

This is an exploratory follow-up designed after the ZTF and initial catalogue results were seen. It is a retry of a failed novelty query, not independent time-series validation.

## Targets

| ZTF light curve | Gaia DR3 source | J2000 RA | J2000 Dec | ZTF r period (d) |
|---|---:|---:|---:|---:|
| ZTFDR-702214200021219 | 204601453027026944 | 72.0820465 | +43.6828423 | 4.878145 |
| ZTFDR-702214200020124 | 204607397261868288 | 72.1367874 | +43.7117500 | 0.133365 |
| ZTFDR-702214200045702 | 204604030007302784 | 71.9790192 | +43.6504211 | 0.139301 |
| ZTFDR-702214200024944 | 204599773696610560 | 72.0556564 | +43.5829086 | 0.841687 |
| ZTFDR-702214200019983 | 204604511043834368 | 72.0890427 | +43.7157822 | 0.115205 |
| ZTFDR-702214200023186 | 204600357812133376 | 72.1016846 | +43.6295471 | 5.539226 |

Coordinates, periods, Gaia matches, successful VSX/SIMBAD responses and the failed VizieR responses are recorded in p157. This study does not change those records.

## Procedure and decision rule

1. For each target, repeat the same unrestricted VizieR 5-arcsecond cone request (`-out.max=3`, `_r` separation) that timed out in p157. Try the primary VizieR host once and, only if that request fails or is incomplete, its Strasbourg mirror once. Do not retry further.
2. Parse the VOTable status. A response is complete only if it is a valid VOTABLE and has no `QUERY_STATUS=ERROR` or `OVERFLOW`. Record the response URL, retrieval time, HTTP status, SHA-256, byte count and table identifiers/descriptions. Do not commit the bulk response.
3. If a complete response lists any nearby catalogue entries, retain `prior_literature_status=insufficiently_checked` pending review of the tables. If it is complete with no rows, and p157's live VSX and SIMBAD checks remain successful with zero matches, record `not_found_in_searched_catalogues`. Any failed/incomplete response leaves the status `insufficiently_checked`.
4. This study reads no independent light-curve data and sends no ATLAS request. An ATLAS validation requires its own committed plan after novelty eligibility is established.

## Limits

The result establishes only what the queried VizieR service returned for these positions and this retrieval time. Catalogue completeness beyond that service and time is not established.
