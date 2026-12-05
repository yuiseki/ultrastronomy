# Bounded VizieR all-catalogue completion recheck through CfA mirror

## Question and scope

For `ZTFDR-598204100004979` / Gaia DR3 `2828937044813337216` (fixed position RA 344.4611511°, Dec +16.5542278°), does a 5-arcsecond all-catalogue positional search complete when the tuple cap is raised to 10,000 on the previously responding CfA VizieR mirror?

This is a new, separately planned method. The earlier candidate inventory request to `vizier.cfa.harvard.edu` returned HTTP 200 but used `-out.max=3` and contained `OVERFLOW`/nested `ERROR`. The just-completed CDS-host request used the larger cap but returned HTTP 404 before a query ran. This plan uses the known responding mirror and changes the output cap; it does not repeat either prior request unchanged.

## Fixed procedure

- Make exactly one request to `https://vizier.cfa.harvard.edu/viz-bin/votable`.
- Omit `-source` to ask the positional search across VizieR catalogues; use `-c=344.4611511+16.5542278`, `-c.rs=5.0`, `-out.max=10000`, and `-out.add=_r`.
- Timeout after 60 seconds and read at most 20 MiB. Execute under the repository's `MemoryMax=8G`, `MemorySwapMax=0`, `CPUQuota=400%` limits.
- Parse the VOTable in memory. Save only request parameters, UTC timestamp, HTTP status, response size and SHA-256, all `QUERY_STATUS` values, the `CatalogsExamined` count, whether a known variability catalogue had a matching result resource, and the fixed completeness decision. Do not save or commit the body, table names, catalogue metadata, or any catalogue row. Discard the body at process exit.

The official VizieR help documents VOTable output, positional searches, and `-out.max` as the maximum tuple count: <https://vizier.cds.unistra.fr/vizier/doc/vizquery.htx> and <https://vizier.cds.unistra.fr/vizier/vizHelp/args.htx> (consulted 2026-12-06). The CfA mirror is used here because the previous candidate request to that host returned a response; this is not an assumption that its catalogue copy or uptime is identical to the CDS host.

## Fixed decision rule

Call this VizieR component complete only if HTTP status is 200, the entire response is read below 20 MiB, the VOTable parses, at least one `QUERY_STATUS` is present and every status is `OK`, there is no overflow/error marker, and a `CatalogsExamined` count is present. A timeout, error, malformed body, missing status, missing examined count, or cap hit is an incomplete search; do not retry within this study.

If complete and no result resource belongs to the known variable-star catalogue set (VSX, GCVS, AAVSO VSX Gaia crossmatch, Gaia DR3 variability summary, or Gaia DR3 variability tables), the previously recorded VSX and SIMBAD non-matches plus this bounded VizieR result support only `not_found_in_searched_catalogues` for those services and this cone. This does not establish global novelty. If any such resource has a match, only record that a relevant match exists; do not store its name, metadata, or row, and keep candidate status pending human scientific review.

No original p251 records or candidate history are rewritten by this recheck. No ATLAS request, catalogue submission, or external announcement is part of this plan.
