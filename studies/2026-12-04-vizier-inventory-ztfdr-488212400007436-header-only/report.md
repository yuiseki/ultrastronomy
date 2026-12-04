# Header-only VizieR inventory retry: `ZTFDR-488212400007436`

## Result

The header-only VOTable retry also failed to complete. IDIA returned HTTP 200 but ended at 583,640 bytes inside an XML token; the CfA mirror returned HTTP 504. The response and SHA-256 are in `evidence/`.

Catalogue novelty remains `insufficiently_checked`, and the p122 object remains `unresolved`. Neither partial mirror response establishes absence from VizieR. No ATLAS request was made because the required novelty check is still incomplete.
