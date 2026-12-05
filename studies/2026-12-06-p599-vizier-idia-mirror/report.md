# p599 VizieR IDIA mirror attempt

## Result

One unrestricted 5-arcsecond VizieR request was sent to the IDIA mirror, which the VizieR service lists as an alternative mirror while access to the Strasbourg site is degraded. The client remained blocked reading the chunked response for more than the planned 120-second wall-clock budget; the process was interrupted after an observed elapsed time of 263 seconds. No response body was retained. HTTP status, response size, hash, and VOTable completion are therefore unavailable.

This is a failed/incomplete search, not a zero-match result. It does not change the p599 candidate's `insufficiently_checked` novelty state, its `unresolved` scientific support state, or its external registration state. No ATLAS request was sent. The earlier p599 result and this failed attempt remain separate records.

## Execution deviation and correction

The first implementation used `urllib`'s socket timeout, which did not enforce the planned total wall time while a chunked response was being read. The request therefore exceeded the plan's 120-second budget before it was stopped. The study script now adds a process-level wall-clock timer so future use enforces the stated bound. No second request was made in this study, and the corrected script was not rerun against the service.

## Limits and next action

The mirror's availability for this particular all-catalogue response remains unestablished. The candidate still needs a completed unrestricted all-catalogue search and interpretation of any relevant results before novelty can be assessed or an ATLAS request can be considered. Repeating this request to another mirror is outside this plan; any later attempt needs a new bounded plan and should account for the observed long response.

No catalogue rows, response body, table names, or catalogue metadata were saved. The compact execution record contains the fixed query, elapsed time at interruption, and the absence of a measurable response hash/status.

Sources: [CDS VizieR service notice and mirror list](https://vizier.cds.unistra.fr/); [CDS notice on degraded Strasbourg services](https://cds.unistra.fr/).
