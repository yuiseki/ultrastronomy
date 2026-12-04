# VizieR novelty recheck: `ZTFDR-488212400015629`

## Result

The unrestricted 5-arcsecond all-catalogue query did not complete on any of the three attempted services. The candidate remains `unresolved`; catalogue novelty remains `insufficiently_checked`. These failures do not show that the object is absent from catalogues.

| Service | Outcome |
|---|---|
| CfA VizieR (original p132 query) | HTTP 200, 1,263,887-byte parseable VOTable; `QUERY_STATUS=ERROR`, reporting `service adql_query is not available yet`. |
| NAOJ VizieR (planned retry) | Curl exit 28 after about 15 seconds, with no response body; the connection timed out. |
| IDIA VizieR (final planned retry) | HTTP 200, 463,943 bytes saved; curl exit 28 after 60 seconds and the VOTable was truncated (`unclosed token`, line 7340). |

The CfA response summary is preserved in p132's `discovery-summary.json`. The NAOJ and IDIA responses, checksums, status, and exact query URLs are preserved in this study's `evidence/`. No ATLAS request was made: the required all-catalogue novelty check remains incomplete.

## Candidate context

The frozen p132 search found matching periodicity in ZTF `r` and `g` (P approximately 0.8954 days). VSX returned a nearby entry at 39.0 arcseconds, outside the candidate's 5-arcsecond matching radius; SIMBAD returned no match within 15 arcseconds. Those targeted results do not replace a completed unrestricted VizieR query.
