# VizieR novelty recheck plan: `ZTFDR-702215100008464`

## Question

Can the official NAOJ VizieR mirror complete the unrestricted 5-arcsecond all-catalogue cone query that timed out at the CfA endpoint during p144?

## Frozen query

- Target: ZTF DR24 object `ZTFDR-702215100008464`, RA 70.6657181°, Dec +43.9654579° (J2000, from p144 evidence).
- Service: official NAOJ VizieR mirror, `https://vizier.nao.ac.jp/viz-bin/votable`.
- Query: unrestricted (no `-source`), `-c=70.6657181+43.9654579`, `-c.rs=5.0`, `-out.max=3`, `-out.add=_r`.
- Completion: HTTP 200, parseable VOTable, and `QUERY_STATUS=OK`. Timeout, truncation, or service error remains incomplete and cannot support catalogue absence.
- Budget: one request with a 60-second network timeout, as a distinct official mirror after the CfA endpoint timed out.

This plan is committed before the request. It does not authorize or include an ATLAS request; the candidate remains `insufficiently_checked` until the novelty search is complete.
