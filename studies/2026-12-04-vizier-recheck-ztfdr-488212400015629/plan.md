# VizieR novelty recheck plan: `ZTFDR-488212400015629`

## Question

Does a completed unrestricted VizieR all-catalogue cone query return any catalogue rows within 5 arcseconds of the ZTF position?

## Frozen query

- Target: ZTF DR24 object `ZTFDR-488212400015629`, RA 285.7524109°, Dec +4.7695036° (J2000, from p132 discovery evidence).
- Service: official NAOJ VizieR mirror, `https://vizier.nao.ac.jp/viz-bin/votable`.
- Query: no `-source` restriction; `-c=285.7524109+4.7695036`, `-c.rs=5.0`, `-out.max=3`, `-out.add=_r`.
- Completion: HTTP 200, parseable VOTable, and no `QUERY_STATUS` other than `OK`. Any timeout, truncation, or service error remains incomplete and cannot support catalogue absence.
- Budget: one request with a 60-second network timeout. This is a retry of the all-catalogue check already in the committed p132 plan, using a distinct official mirror.

This plan is committed before sending the request. No independent-survey data or credentials are used.
