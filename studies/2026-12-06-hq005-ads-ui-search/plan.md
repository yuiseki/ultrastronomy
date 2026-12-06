# Direct NASA ADS interface search for HQ-005

## Question and scope

Does NASA ADS's own public search interface expose a prior paper or period report for the independently supported candidate Gaia DR3 `2828937044813337216` (`ZTFDR-598204100004979`)? This is a bounded literature screen; it is not a catalogue search, does not satisfy the unrestricted VizieR novelty gate, and cannot establish novelty from a no-result response.

## Frozen search

- Use the public ADS web interface only; no API credentials, `.env` access, or authenticated API calls.
- Make at most three exact searches: Gaia DR3 source ID `2828937044813337216`; ZTF identifier `ZTFDR-598204100004979`; and coordinates plus period `344.461175 +16.554323 1.623919`.
- Open only the resulting ADS search pages and any directly relevant paper records shown by the interface. Do not broaden to author/name searches in this study.
- Record the exact URL and query, access time, whether the interface loaded, displayed result count if available, and any directly relevant title/bibcode and stated period. Do not treat snippets or search-engine output as paper evidence.
- Stop after the three searches or on an access failure. No retries, alternate search service, candidate state change, ATLAS request, or catalogue submission in this study.

## Interpretation rule

A directly relevant paper record is evidence of prior literature and will be reported with its bibliographic identifier and the passage or metadata inspected. An empty, inaccessible, or JavaScript-only response is inconclusive. Any outcome leaves the unrestricted VizieR requirement, VSX/SIMBAD requirements, novelty state, scientific state, external-registration state, and human-action state unchanged. Preserve all existing candidate records.

This plan is committed before opening ADS result pages.
