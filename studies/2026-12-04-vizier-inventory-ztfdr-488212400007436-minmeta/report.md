# Compact VizieR inventory retry: `ZTFDR-488212400007436`

## Result

The compact-metadata VOTable query also did not complete. IDIA returned HTTP 200 but ended at 1,021,745 bytes inside a field description, so the response is not parseable as a complete VOTable. The CfA mirror returned HTTP 504. The response hashes and partial body are retained in `evidence/`.

Catalogue novelty remains `insufficiently_checked`; the p122 candidate remains `unresolved`. Partial VizieR output is not evidence of absence. ATLAS is still ineligible until a complete all-catalogue search succeeds.
