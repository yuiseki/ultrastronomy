# VizieR ALLSTANDARD metadata-route result

**Status:** incomplete; one bounded method check, not an all-catalogue source search.

The documented static `tables/ALLSTANDARD` route was attempted once after the separate `TAP_SCHEMA.columns` synchronous query timed out. The GET also timed out after 60.559 seconds, with no HTTP response, bytes, hash, XML parse, or aggregate. No table identifiers were retained and no retry or mirror was used. The attempt record is `evidence/attempt.json`.

This result shows only that both bounded metadata routes timed out in this runtime. It does not establish catalogue absence, VizieR-wide unavailability, or candidate non-detection. Repeated calls to these routes are stopped. HQ-003 and p489/p490/p492/p500 novelty remain incomplete. A useful future method would need to use a distinct, operationally tested catalogue index or a pre-registered relevant-catalogue subset, with an explicit completeness rule; no candidate state was changed here.
