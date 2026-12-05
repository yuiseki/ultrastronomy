# Bounded p251 VizieR positional recheck through the NAOJ mirror: result

The one preregistered request to the NAOJ VOTable endpoint timed out before an HTTP response was received (`URLError: timed out`, 60.1 s, zero response bytes). No VOTable, catalogue count, or match result was obtained. This provides no novelty evidence; Gaia DR3 `2828937044813337216` remains `insufficiently_checked` for novelty.

Only bounded request provenance and the timeout are retained in `evidence/recheck.json`; no response body or catalogue rows were stored. The request ran under the repository's 8-GiB/400%-CPU resource scope. No retry was made.

Together with the separate CDS 404, CfA `QUERY_STATUS=ERROR`, and IDIA body-read timeout, all four attempted routes have failed to produce a complete inventory. The official status page still describes degraded CDS-hosted services and cautions that mirror catalogue coverage differs. No further immediate request to the VizieR service family is justified; a successful single-mirror response would also require checking its catalogue coverage before supporting a global novelty statement. No candidate state or historical record was changed.
