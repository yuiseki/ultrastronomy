# Bounded VizieR all-catalogue completion recheck: Gaia DR3 `2828937044813337216`

## Question

Can a single VizieR positional query at the p251 candidate's fixed Gaia DR3 position complete its all-catalogue search when the output-row cap is raised from the historical value of 3?

This is a candidate-specific novelty check, not a new sky search. The target is `ZTFDR-598204100004979` / Gaia DR3 `2828937044813337216`, coordinates RA 344.4611511°, Dec +16.5542278°. Existing VSX (60 arcsec), SIMBAD (15 arcsec), and targeted VizieR checks reported no variable-star catalogue match. The cached unrestricted VizieR attempt used a 5 arcsec radius and `-out.max=3`, returned HTTP 200 but contained `OVERFLOW` and nested `ERROR` statuses. Its result is preserved and does not establish novelty.

## Fixed method

- Service: official CDS VizieR positional search endpoint `https://vizier.cds.unistra.fr/viz-bin/votable`.
- Search: omit `-source` to use VizieR's positional search across the catalogue service; use the same fixed 5 arcsec radius as the earlier inventory attempt.
- Output cap: `-out.max=10000`, replacing the earlier cap of 3. This one query is the entire planned request; do not automatically retry or fan out to other hosts.
- Timeout: 60 seconds; maximum response body held in memory: 20 MiB. Run retrieval under the repository's 8 GiB memory / 400% CPU scope.
- Do not save or commit the response body, catalogue rows, table identifiers, catalogue metadata, or copied source data. Save only URL parameters, retrieval time, HTTP status, body byte count and SHA-256, parsed status values, the server's catalogues-examined count, response-completeness indicators, and a boolean indicating whether any returned resource is a known variability catalogue. The raw body is discarded after parsing.

The official VizieR interface describes positional search across 32,008 tables and the META catalogue as the catalogue/table directory (checked 2026-12-06): <https://vizier.cds.unistra.fr/cgi-bin/VizieR> and <https://vizier.cds.unistra.fr/local/cgi-bin/VizieR?-source=META>. This method uses the positional-search path rather than the two previously timed-out TAP metadata routes.

## Decision rule fixed before the request

The all-catalogue component is complete only if the request receives HTTP 200, the full bounded response is read below the byte cap, the VOTable parses, every `QUERY_STATUS` is `OK`, no overflow/truncation/error marker exists, and the service reports a catalogue-examined count. If any condition fails, record the reason and retain `insufficiently_checked`; do not retry in this study.

A complete response with no returned match in the known variability-catalogue resources, together with the already recorded VSX and SIMBAD non-matches, supports only `not_found_in_searched_catalogues` for these searched services. It does not establish that the object is new, independently supported (that state is already supported by the separate ATLAS study), or externally registered. If a variable-catalogue match exists, report its presence without storing protected catalogue metadata or rows; a human-readable candidate-state change requires a separate review of the match.

## Limitations

This one-candidate search does not resolve the other ten priority objects. A service response marked complete is bounded by VizieR's own service/catalogue coverage and the fixed 5 arcsec cone. No candidate history is rewritten by this plan. Existing repository copies of earlier responses are not deleted or altered.
