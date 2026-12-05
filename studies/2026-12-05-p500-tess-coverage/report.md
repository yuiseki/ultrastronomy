# p500 candidate TESS coverage metadata result

**Status:** archive response retrieved, target coverage unresolved because the local parser stopped before examining the returned rows. No TESS product was downloaded and no independent variability result exists.

The single MAST Mashup request returned HTTP 200, service status `COMPLETE`, 15,317 bytes, and 14 rows on page 1 after 29.351 seconds. The response and request hashes and counts are in [`evidence/coverage.json`](evidence/coverage.json). The client then raised `KeyError: 0` while reading the response's `paging` field, before it filtered rows for `obs_collection == TESS`. The response body was not retained, so no sector, product type, time coverage, or target-level TESS availability can be recovered from this run.

The network request succeeded; the scientific check did not. The one-request plan is exhausted, and no retry was made. The candidate remains `unresolved`; the metadata response cannot be treated as a TESS non-detection or validation. A future attempt requires a new committed plan with the corrected parser and a separately justified request budget.
