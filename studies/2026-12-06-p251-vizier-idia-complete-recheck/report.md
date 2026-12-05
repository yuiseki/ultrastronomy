# Bounded VizieR all-catalogue completion recheck through IDIA mirror: result

The one planned request received HTTP 200, but the response body read timed out after 60 seconds. No body bytes, parseable VOTable, catalogue count, or query status were received. The response is incomplete and provides no novelty evidence. The p251 candidate remains `insufficiently_checked` for novelty; no candidate history changed.

Only compact provenance and the timeout are retained in `evidence/recheck.json`; no VizieR response body or catalogue data is stored. The request ran under the 8-GiB/400%-CPU resource scope. No retry was made in this study.

Together with the separately recorded CDS 404 and CfA `QUERY_STATUS=ERROR`, this establishes that the three attempted routes did not produce a complete inventory in these runs. It does not establish that VizieR has no relevant entry. Further immediate requests to the same degraded VizieR service family are stopped; candidate novelty stays unresolved pending service recovery or a separately justified method.
