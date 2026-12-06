# Exploratory VizieR `J/*` wildcard pilot for HQ-005

## Question

Can the official VizieR documented category-wildcard interface return a bounded, parseable positional result for the journal-catalogue family without invoking the failed unrestricted all-catalogue VOTable route?

This is an exploratory, candidate-specific partial screen for Gaia DR3 `2828937044813337216` (`ZTFDR-598204100004979`, HQ-005). It cannot complete the project's unrestricted all-catalogue novelty requirement and cannot change the candidate's novelty or scientific state.

## Frozen query

- Position (J2000): `344.461175°, +16.554323°`.
- Radius: 5 arcsec.
- Source selector: `J/*`, the documented journal-catalogue category wildcard.
- Service: CfA Harvard VizieR mirror, `https://vizier.cfa.harvard.edu/viz-bin/asu-tsv`.
- Output: TSV; `-out.max=100` (per table); include separation `_r`.
- Request cap: exactly one request, timeout 90 seconds, no retry.
- Rationale for this alternative: it uses one explicitly selected catalogue family and the ASU TSV endpoint, not the earlier all-catalogue VOTable request that returned overflow and an ADQL service error. The official VizieR status page lists the CfA mirror as an alternative during the Strasbourg service incident. The server-side result is unknown before this plan is committed.

## Assessment and stopping rule

Record UTC time, URL and encoded parameters, HTTP status, body byte count, SHA-256, parser status, truncation/error markers, and the number of returned tables and rows. Do not save the raw response body in Git. If a row appears within 5 arcsec, record only the catalogue/table identifier and the minimum citation or period evidence needed to assess a possible prior variable-star report. Reject rows outside the cone.

Any HTTP failure, service error, parse failure, truncation, or timeout ends the pilot immediately; do not retry the request or switch endpoints in this study. A complete, clean `J/*` response with no relevant row is recorded only as a negative result for this catalogue family. The remaining catalogue categories, VSX, and SIMBAD remain separate requirements; novelty stays `insufficiently_checked` until the complete project gate is met.

No ATLAS request, submission, candidate-state change, or claim of discovery is authorized by this pilot.
