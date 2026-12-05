# p502 independent follow-up: request outcomes

Date: 2026-12-05 (UTC). This records bounded metadata requests only. No catalogue rows or downloaded time series are stored here.

## Novelty routes

- The p502 five-arcsecond global VizieR response was partial and reported `QUERY_STATUS=ERROR` (`adql_query` unavailable), so it did not complete an all-catalogue inventory.
- Frozen official CDS VizieR host attempt: 2026-12-05T14:39:06Z, HTTP 404. Stopped this route as planned.
- One planned `webviz.cds.unistra.fr` alternate attempt: DNS resolution failed (`Name or service not known`). Stopped this route; no retry. Neither failed request establishes catalogue absence or novelty.
- The targeted p502 searches that did complete (12 of 13) returned no rows, but their defined catalogues/coverage do not substitute for the incomplete global search. Candidate novelty remains **incomplete**.

## TESS / TGLC routes

- Exact TIC `147561605`, provenance `TESS-SPOC`: HTTP 200, MAST status COMPLETE, zero rows. This means no exact product under that query, not no TESS sky coverage.
- Exact TIC `147561605`, provenance `TGLC`: HTTP 200, MAST status COMPLETE, zero rows (343-byte response, as recorded during the query; response hash was not retained in the earlier note).
- After registering `gaia-id-tglc-addendum.md` in commit `f9dc70a`, one `Mast.Caom.Filtered` request was made for `obs_id` free-text wildcard `hlsp_tglc%1071026378173452672%` and `provenance_name=TGLC`, with the columns specified in the addendum. At 2026-12-05T14:46:40.623567Z the client timed out during the read after 60 seconds. No HTTP status or response body was received, so row count and response hash are unavailable. Per the addendum, this TGLC Gaia-ID route is now stopped; no retry and no product request.

## Current assessment

The p502 object `ZTFDR-841207200001955` remains an **unresolved candidate**. Its two-band ZTF periods and local catalogue cross-matches are exploratory evidence; no independent TESS light curve was recovered in these queries, attribution remains unverified, and global novelty remains incomplete. No ATLAS request is authorized by the frozen plan, and none was sent. A timeout is an access limitation, not a scientific null result.

## Reproducibility and limits

The query parameters, time, service and client outcome above are sufficient to describe the attempted Gaia-ID lookup, but its timed-out response cannot be hashed because no response bytes arrived. Earlier TIC-query response hashes were not preserved in the notes available to this follow-up. Raw responses were not written into the repository. The documentation-backed alternative route and stopping limits are in `gaia-id-tglc-addendum.md`; source pages are linked there.
