# Bounded p251 VizieR positional recheck through the NAOJ mirror

## Question and scope

Can the official NAOJ VizieR mirror return a complete 5-arcsecond positional-search response for the independently supported source Gaia DR3 `2828937044813337216` / ZTFDR `598204100004979` at RA 344.4611511°, Dec +16.5542278°?

Previous single-request studies are preserved: the CDS VOTable host returned 404; CfA returned an incomplete response with `QUERY_STATUS=ERROR`; and IDIA returned HTTP 200 headers but timed out while reading the body. The CDS service-status page currently lists NAOJ as a mirror and warns that large catalogues may not be available at every mirror: <https://vizier.cds.unistra.fr/> (checked 2026-12-06). This is a different host, not a retry of the failed requests.

## Fixed method

- Make exactly one request to `http://vizier.nao.ac.jp/viz-bin/votable`.
- Use an unrestricted positional search (no `-source`) with `-c=344.4611511+16.5542278`, `-c.rs=5.0`, `-out.max=10000`, and `-out.add=_r`.
- Timeout at 60 seconds; read no more than 20 MiB. Run under `MemoryMax=8G`, `MemorySwapMax=0`, and `CPUQuota=400%`.
- Parse in memory and retain only request provenance, status, response size/hash, VOTable parse result, `QUERY_STATUS` values, `CatalogsExamined`, known-variable-catalogue match boolean, and completion fields. Never retain the response body, catalogue identifiers, metadata, or rows.

## Locked interpretation

The response is service-complete only if HTTP 200, full body under the cap, successful VOTable parse, one or more `QUERY_STATUS` values all `OK`, no overflow/error marker, and a `CatalogsExamined` value are all present. Otherwise it is incomplete and no retry occurs in this study.

Even if this rule passes, a response from one mirror does not prove coverage of all VizieR catalogues because official documentation warns that mirror inventories differ. Therefore this experiment alone cannot upgrade p251 novelty from `insufficiently_checked`; it only tests the alternate route and notes whether a known variable-catalogue resource matched. No candidate history is rewritten. No ATLAS request, catalogue submission, or external announcement is part of this study.
