# p500 candidate TESS coverage metadata check

- Date: 2026-12-05 UTC.
- Mode: exploratory archive-availability check; not a variability validation and not a novelty search.
- Target: p500 survivor `ZTFDR-702215400013147`, Gaia DR3 `204468553853785344`, TIC `391408740`; the existing p500 record associates the TIC within 0.089 arcsec and gives Tmag 15.493. The archival match is a prior committed crossmatch, not recomputed here.
- Question: does MAST expose any TESS observation metadata at the target position, and if so what are the sectors/time coverage and product types?
- Request: one MAST Mashup `Mast.Caom.Cone` POST to `https://mast.stsci.edu/api/v0/invoke` at the recorded target coordinates, radius 1 arcsec, page 1 with page size 200, 45-second client timeout. This follows the official MAST Mashup API pattern and TESS archive docs: https://archive.stsci.edu/files/live/sites/mast/files/home/news/archived-newsletters/_documents/2017-06.pdf and https://outerspace.stsci.edu/pages/viewpage.action?pageId=191169000
- No light curves, pixel files, or other data products will be downloaded. Do not query neighboring targets or issue follow-up API requests in this study.
- Retention: record request hash/time, response hash/bytes/status, total row count and only the TESS observation identifiers, sector/time coverage, and product types necessary to plan a later analysis. No response body or unrelated mission rows are stored.
- Stop rule: one request only. An API failure, no TESS rows, ambiguous target association, or metadata-only coverage is not a scientific non-detection and cannot change the candidate's `unresolved` state.
