# VizieR schema-inventory feasibility result

**Status:** incomplete; this was a one-request metadata-method check, not a candidate catalogue search.

The single committed TAPVizieR `TAP_SCHEMA.columns` request timed out after 60.357 seconds. There was no HTTP status, response body, parsed row, or table inventory. The request count was one. The query hash, timestamp, elapsed time, and zero-byte response are recorded in `evidence/schema-attempt.json`; no service response or restricted catalogue metadata was retained. A second, separately planned GET to the documented static `tables/ALLSTANDARD` metadata route also timed out within its 60-second budget; see [that route's report](../2026-12-05-vizier-allstandard-metadata/report.md). Neither failed method was retried.

This attempt establishes only that this endpoint/query combination did not return within the fixed budget in this run. It does not show that VizieR has no catalogues, that any candidate is absent, or that the API is generally unavailable. No retry or mirror was used. Repeating the same request would not be informative without a changed, independently justified method; no such method is selected here.

Candidates whose all-catalogue inventory is incomplete remain `insufficiently_checked`. This includes HQ-003 and the recent p489, p490, p492, and p500 survivors. Their novelty states and candidate histories were not changed. A future method must first commit a bounded plan that enumerates catalogues through a documented, low-cost index or uses a predeclared set of relevant catalogues, and must define how truncation/completeness is detected. Only source-level matches and compact provenance may be retained in Git under `docs/data-terms.md`.
