# Final VizieR novelty retry plan: `ZTFDR-488212400015629`

The frozen p132 plan requires a completed unrestricted 5-arcsecond all-catalogue VizieR query. The original CfA query returned a VOTable with `QUERY_STATUS=ERROR` (`adql_query` unavailable); the committed NAOJ retry plan was also attempted and timed out with no body. This is the third and final service attempt for this candidate.

- Position: RA 285.7524109°, Dec +4.7695036° (J2000); radius 5.0 arcsec.
- Mirror: `https://vizier.idia.ac.za/viz-bin/votable`.
- Query: unrestricted (no `-source`), `-out.max=3`, `-out.add=_r`.
- Timeout: 60 seconds; one request only.
- Completion requires HTTP 200, a parseable VOTable and `QUERY_STATUS=OK`. Otherwise the candidate remains `insufficiently_checked`.

This is the final retry in the three-attempt budget. No changes to the position, radius, or catalogue scope are permitted.
