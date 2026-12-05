# Current VizieR CGI form route check

## Result

The one planned request to `https://vizier.cds.unistra.fr/cgi-bin/VizieR` returned HTTP 404 (`text/html`) after 0.833 seconds. It delivered 4,245 bytes and a closing HTML tag, but HTTP failure means no query ran and the intact-route criterion failed. The response body was discarded; only its digest and generic indicators are in [`evidence/attempt.json`](evidence/attempt.json). No retry or alternate host was used.

## Interpretation

The indexed official VizieR page's `/cgi-bin/VizieR` URL was not usable from this runtime at request time. This is consistent with an unavailable or redirected service path; it is not evidence about the candidate's catalogued status. HQ-002 remains `insufficiently_checked`; no candidate history or novelty state changed.

A distinct mirror, `vizier.astro.unistra.fr`, appears in current VizieR search results but was not among the six mirrors in the older 54-attempt study. Any test there would be one separately planned request; no mirror sweep is justified. The old result and this request remain distinct evidence. Sources: [CDS VizieR form](https://vizier.cds.unistra.fr/cgi-bin/VizieR), [VizieR mirror landing page](https://vizier.astro.unistra.fr/).
