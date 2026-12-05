# HQ-003 VizieR batched recheck: attempt result

**Outcome:** incomplete. HQ-003 remains `insufficiently_checked` for novelty.

The metadata-first, split-query plan was committed before the request (`86e5bc0`). One metadata-only all-catalogue request was sent to the fixed CfA ASU VOTable mirror for Gaia DR3 `4408522284236062592`, at the pre-recorded position and 5-arcsecond radius. It returned HTTP 500 and a 586-byte HTML server-error page, not a VOTable. Its SHA-256 is recorded in [`evidence/metadata-attempt.json`](evidence/metadata-attempt.json). The response body remains outside Git. Because no catalogue list was returned, no named-table batches were issued; no catalogue was counted as searched in this attempt.

This method change avoided repeating the earlier large all-catalogue result request, but the metadata endpoint still failed. We did not retry the same request or switch mirrors under this locked plan. The previous failures for HQ-003 and two related targets are documented in `studies/2026-12-02-vizier-allcatalogue-recheck/`. This result establishes a service/request failure only; it is not a catalogue non-detection and does not change the novelty state or the maintainer's VSX submission.

**Request count:** one. **Completed VizieR tables:** zero. No catalogue response was committed. A future method or mirror change needs a separately committed plan.
