# VizieR TAP asynchronous metadata-path pilot — result

## Result

The single planned job-creation request to TAPVizieR `/TAPVizieR/tap/async` ended with `URLError` after 10.290 seconds. No HTTP status, response body, or UWS job reference was received, so there was no job to poll or delete. The metadata query did not run and no catalogue-table count was obtained. Bounded evidence is in [`evidence/attempt.json`](evidence/attempt.json); no response body or service error text was retained.

## Interpretation

This attempt establishes only that the job-creation request could not reach a usable response in this runtime. It does not establish that TAPVizieR or its catalogues are unavailable everywhere, and says nothing about any candidate's catalogue status. It also does not test the query itself, asynchronous polling, or result parsing. HQ-002 and all other novelty states remain unchanged.

The official [CDS VizieR status page](https://vizier.cds.unistra.fr/) currently reports degraded access to Strasbourg-hosted services during incident response. Its separate [TAPVizieR page](https://tapvizier.cds.unistra.fr/TAPVizieR/) documents API access, and the [TAPVizieR query-mode page](https://tapvizier1.cds.unistra.fr/adql/about.html) identifies asynchronous execution as the mode used by the web interface. The tested TAP endpoint was unreachable before those protocol features could be evaluated.

## Next step

Do not repeat the CDS endpoint probes while the documented service condition remains unchanged. Revisit the official status page before a later planned attempt. The previous six-mirror audit and the bounded CDS, mirror, synchronous TAP, and asynchronous TAP attempts remain separate failures; none constitutes a completed all-catalogue search. Until a complete search is available, novelty remains `insufficiently_checked`.
