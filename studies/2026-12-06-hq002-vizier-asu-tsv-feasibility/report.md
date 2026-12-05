# Canonical CDS ASU-TSV route feasibility result

## Result

**The planned request did not reach a usable query response.** The single request to `https://vizier.cds.unistra.fr/viz-bin/asu-tsv` returned HTTP 404 (`text/html`) in 3.723 seconds. No response bytes were captured, no table section or status marker was parsed, and the intact-response rule failed. There was no retry or alternate-host request. Evidence is [`evidence/attempt.json`](evidence/attempt.json).

The recorded SHA-256 is for the zero bytes captured by the client, not for a complete HTTP error body: `urllib` raised `HTTPError` before the script streamed the error body. No raw body was saved or printed. This is a limitation of the attempt record, not evidence that the HTTP error body was empty.

## Interpretation

This exact URL path is unavailable in this runtime. It does not show that the current VizieR service is unavailable, nor does it establish whether any catalogue contains the target. HQ-002 (`Gaia DR3 4408609661049194368`) remains independently supported scientifically, but its novelty remains `insufficiently_checked`. Its earlier VOTable inventory response was incomplete; this attempt supplies no replacement evidence.

Official VizieR documentation now exposes a CDS-hosted form under `/cgi-bin/VizieR`, while the older ASU summary documents `/viz-bin/asu-tsv`. That path difference suggests one concrete next endpoint to test, without repeating this 404 URL. Any such request requires its own committed plan. Sources: [current CDS-hosted VizieR form](https://vizier.cds.unistra.fr/cgi-bin/VizieR), [ASU output-format documentation](https://vizier.cds.unistra.fr/doc/asu-summary.htx).
