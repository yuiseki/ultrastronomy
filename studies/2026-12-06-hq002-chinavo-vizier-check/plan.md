# HQ-002 candidate VizieR mirror completion check (China-VO)

## Question and status before this study

Can the documented China-VO VizieR mirror return a complete all-catalogue positional search for the independently ATLAS-supported HQ-002 candidate, Gaia DR3 `4408609661049194368` (`ZTFDR-430213100003325`)? Its prior VizieR responses are incomplete (`OVERFLOW`/`ERROR`), so the candidate's novelty remains `insufficiently_checked`.

This is an exploratory, candidate-specific service check. It does not change the source discovery record or claim global novelty. The target, coordinates, and query method were already known before this plan; this study's new data are not read until after this plan is committed.

## Fixed request

- Use exactly one GET to the official CDS-documented China-VO mirror endpoint `https://vizier.china-vo.org/viz-bin/votable`.
- Search the all-catalogue positional endpoint by omitting `-source`.
- Fixed target center: RA `245.359139°`, Dec `+0.812494°`, radius `5.0` arcsec. These are the coordinates in the canonical ATLAS queue for this Gaia source.
- Parameters: `-c=245.359139+0.812494`, `-c.rs=5.0`, `-out.max=10000`, `-out.add=_r`.
- One request only: 60-second timeout, 20 MiB maximum body, no retry, no redirects/fallbacks. Run with `MemoryMax=8G`, `MemorySwapMax=0`, `CPUQuota=400%`.
- Parse VOTable in memory. Retain only request time and parameters, HTTP status, bytes, SHA-256, parse status, `QUERY_STATUS` values, catalogue count, a boolean for a matching variable-star catalogue resource, and the fixed completion outcome. Do not write response bodies, catalogue names/titles/metadata, row values, or source identifiers from the response.

## Locked interpretation

VizieR is complete for this query only if HTTP 200 is received, the response is fully read below 20 MiB, it parses as VOTable, at least one `QUERY_STATUS` exists and every value is `OK`, there is no error/overflow marker, and `CatalogsExamined` is present. Otherwise the search is incomplete and there is no retry in this study.

The relevant-resource boolean checks only the predeclared variable-star resources: AAVSO VSX, GCVS, Gaia DR3 variability summary, Gaia DR3 variability tables, and the VizieR variability summary tables. A match keeps the candidate's prior-literature assessment for human review. A complete search with no such resource match, combined with the existing VSX and SIMBAD non-matches, supports only `not_found_in_searched_catalogues` within the checked services and cone; it does not establish that the object is globally unknown or eligible for external submission. No candidate state, ATLAS job, or VSX/HUMAN_QUEUE entry changes in this study.

## References and data handling

The official CDS VizieR status page, checked 2026-12-06, documents China-VO as a mirror and notes that catalogue availability differs across mirrors: <https://vizier.cds.unistra.fr/>. The existing studies found CDS, CfA, IDIA, NAOJ, and `vizier.astro.unistra.fr` routes incomplete or unreachable; China-VO has not been tested in the repository. The raw response is transient and discarded because per-catalogue redistribution rights vary; only non-content provenance and aggregate completion fields are retained.
