# Bounded VizieR all-catalogue completion recheck through IDIA mirror

## Question and scope

Can the official IDIA VizieR mirror return a complete all-catalogue positional result for the already independently supported p251 source, Gaia DR3 `2828937044813337216` / ZTFDR `598204100004979`, at RA 344.4611511°, Dec +16.5542278°?

Prior attempts are preserved in separate studies. The CDS-host VOTable endpoint returned HTTP 404 before query execution. The CfA VizieR mirror returned a parseable response for 136 catalogue candidates but included `QUERY_STATUS=ERROR`; it was not complete. The current VizieR service-status page lists IDIA as an alternative mirror while the Strasbourg host is degraded: <https://vizier.cds.unistra.fr/> (checked 2026-12-06). This one request changes the service host to the separately hosted IDIA mirror; it does not retry the prior endpoint or claim that the mirror has an identical catalogue snapshot.

## Fixed method

- Request exactly once from `https://vizier.idia.ac.za/viz-bin/votable`.
- Positional search with no `-source` restriction, fixed 5 arcsec radius, `-out.max=10000`, and `-out.add=_r`.
- Timeout 60 seconds and cap the response at 20 MiB, under `MemoryMax=8G`, `MemorySwapMax=0`, and `CPUQuota=400%`.
- Parse only in memory. Retain the timestamp, endpoint and parameters, status, byte count, body SHA-256, all `QUERY_STATUS` values, service `CatalogsExamined` value, variable-catalogue-match boolean, overflow/error boolean, and completion decision. Do not store the response body, catalogue identifiers, metadata, or rows.

## Fixed completion and interpretation rules

The VizieR component is complete only when HTTP 200, a full body below 20 MiB, parseable VOTable, at least one `QUERY_STATUS` with all statuses `OK`, no overflow/error marker, and a reported `CatalogsExamined` count are all present. Otherwise record the failure and do not retry in this study.

If complete with no returned result resource from VSX, GCVS, `II/366/catv2021`, `I/358/varisum`, or `I/358/vrmod`, the old scoped VSX/SIMBAD results plus this mirror's positional catalogue search support only the limited status `not_found_in_searched_catalogues`. If any such variable-catalogue resource has a match, record only that a relevant match exists and request human review; do not save the match's name, data, or metadata. Even a complete non-match does not establish discovery, independent support (already recorded separately), or external registration.

No candidate file or historical study is rewritten here. No ATLAS request, catalogue submission, or external announcement is authorized by this study.
