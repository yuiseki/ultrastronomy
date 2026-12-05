# Bounded VizieR all-catalogue completion recheck through CfA mirror: result

The single preregistered request returned HTTP 200 and a parseable VOTable (1,418,640 bytes; SHA-256 `6217721c183ae04168464b67638a96e5e8b74f6d91faef22c167ec7c4ace39b3`). The service reported 136 catalogues examined. However, the response contained `QUERY_STATUS=ERROR`; therefore the all-catalogue response is incomplete under the plan. It did not establish absence from VizieR. No candidate state changed.

The raw response body and catalogue metadata were discarded. Only compact status and hash provenance is retained in `evidence/recheck.json`. The fixed 60-second timeout and 20-MiB response bound were respected; no retry was made in this study.

This result is consistent with a VizieR service-side failure affecting the all-catalogue route, but the response body was intentionally not retained under the data-terms policy, so the underlying error cause was not diagnosed. The next bounded alternative, if attempted, must use a separately documented VizieR mirror; it must not be described as a complete catalogue search unless all planned completion checks pass.
