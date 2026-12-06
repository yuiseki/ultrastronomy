# Gaia DR3 variability flags via ARI TAP

- **Mode:** bounded follow-up to the incomplete ESA Gaia Archive cross-check; this is a distinct endpoint and a fixed six-source query.
- **Plan fixed before query:** 2026-12-06. The ESA Gaia Archive synchronous request returned HTTP 503 and produced no source flags. This study will make exactly one request to ARI's documented Gaia DR3 TAP service at `https://gaia.ari.uni-heidelberg.de/tap/sync`.
- **Sources:** Gaia DR3 `4408556953212027520`, `4408609661049194368`, `4408522284236062592`, `4409349323138564352`, `4281707018268524928`, and `2828937044813337216`, the six sources with existing `independently_supported` ATLAS evidence selected in the preceding committed study.
- **Query:** retrieve only `source_id` and `phot_variable_flag` from `gaiadr3.gaia_source` for these exact IDs. Request CSV with a 45-second timeout and a 1 MiB response cap. No retry or alternate route within this study.
- **Completeness rule:** a complete result requires HTTP 200, parseable CSV with both requested columns, each of the six IDs represented exactly once, and no unrequested rows. Missing IDs, duplicate IDs, malformed data, timeout, oversized responses, or any non-200 status make the study incomplete.
- **Interpretation:** record only returned Gaia DR3 variability-flag values. This is catalogue metadata, not independent time-series validation, proof of variability attributable to the source, or a novelty check. Existing support, novelty, registration, and queue states will not change.
- **Data handling:** retain query hash, request time, response status, byte count, response hash, parse/completeness status, and the six result values if complete. Do not retain raw response bodies.
- **Attribution:** Gaia data are CC BY-NC 3.0 IGO; credit `ESA, Gaia DPAC`. The result is served by ARI's Gaia TAP mirror.

The source data must not be queried until this plan and its runner are committed.
