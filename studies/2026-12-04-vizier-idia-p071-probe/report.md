# IDIA VizieR response probe for p071

The probe used the position of Gaia DR3 `204854826030297472` recorded in p071. It did not alter the candidate's scientific or novelty state.

| Request | Result |
|---|---|
| Unrestricted 5-arcsecond cone VOTable, one row per table, distance column only | HTTP 504 Gateway Timeout |
| Unrestricted `-meta=all`, unlimited metadata count | HTTP 200, 425,853 bytes, but the response did not close with `</VOTABLE>` and XML parsing failed at line 6130, column 2 |

The raw incomplete metadata response is retained in the local cache by SHA-256; only its hash and size are recorded in this repository. The probe therefore does not provide a complete table inventory. IDIA did return HTTP 200 for a Gaia DR3 metadata-only check in an earlier endpoint smoke test, but that establishes neither full Gaia row access nor complete mirror coverage. p071 remains `insufficiently_checked`; no ATLAS request or candidate state change follows from this probe.

The next viable route requires a mirror or query strategy that returns a closed, complete unrestricted result, including an explicit check for VizieR overflow/error status and sufficient rows to avoid per-table truncation. No novelty conclusion can be drawn from these partial responses.
