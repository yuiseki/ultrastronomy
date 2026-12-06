# Novelty screen for p662 survivor ZTFDR-702211100001981

## Findings

The Gaia DR3 metadata query returned one source within 5 arcsec, Gaia DR3 `204366810372579200`, at 0.064 arcsec. It has `phot_variable_flag=NOT_AVAILABLE`, no Gaia epoch photometry, G=17.248775 and RUWE=0.9803. This helps identify the source but provides neither a prior variability classification nor independent period recovery.

The other three endpoint responses could not be interpreted as catalogue results:

- VSX returned HTTP 200, but the response shape did not match the expected API structure (`AttributeError` while parsing); no match count was established.
- SIMBAD TAP at the IDIA mirror returned HTTP 400. The request used CSV serialization and the planned one-attempt limit was observed.
- The unrestricted VizieR IDIA-mirror request returned HTTP 200, but the body was not parseable as a VOTable XML document. No query-completion status or catalogue rows could be established.

Each endpoint was called once. The stored evidence contains retrieval times, statuses, hashes and minimal Gaia metadata, not raw responses. No retry or endpoint substitution was made. The full novelty screen is incomplete; the novelty state remains `insufficiently_checked`. No ATLAS request was made. The candidate's scientific state remains `unresolved`, and the 23.824 d period has not been independently reproduced.

## Interpretation and next step

The Gaia match is close and its RUWE is near unity, but this alone cannot rule out blending, prove variability, or establish novelty. The target therefore remains a potentially interesting research lead, not a newly discovered object. The VSX, SIMBAD and VizieR failures may reflect service or request-format problems; this study cannot distinguish those causes. Before any further request, inspect service documentation and response handling to design a materially different, bounded attempt. If unrestricted VizieR catalogue coverage cannot be established, keep the candidate off the high-novelty list and do not send ATLAS under the repository workflow.

The one-shot plan and script were committed as `ca066ef` before these queries. Exact response hashes and the machine-readable summary are in [`evidence/catalogue-screen.json`](evidence/catalogue-screen.json). The parent HATS result is [p662](../2026-12-06-hats-n5-363-p662/report.md).
