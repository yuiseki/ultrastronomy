# Pre-registered TESS-SPOC route for p489/p490/p492

- **Registered:** 2026-12-06, before this query.
- **Purpose:** a distinct independent-data route after the exact-TIC TGLC lookup returned zero rows. This does not retry TGLC or reinterpret its result.

## Fixed query and budget

Make at most one official MAST `Mast.Caom.Filtered` request with `provenance_name=TESS-SPOC` and exact `target_name` values `[391490272, 391255162, 391706127]`. Request only observation ID, collection, target name, sector/sequence, time bounds, and position. Record UTC time, filters, HTTP/service status, row count, response byte count, and SHA-256; do not save raw catalogue rows in Git.

If there are no rows or the request fails, stop this TESS-SPOC route without retrying. No result means only that this exact product lookup yielded no record, not that TESS did not observe the field. If observations are returned, make one `Mast.Caom.Products` metadata request only for their IDs. Then retrieve at most one single-sector light curve with compressed size ≤128 MiB and ≥20 days of usable baseline, selecting by the already frozen p490 → p489 → p492 ranking in `plan.md`. Do not fetch target-pixel files, FFIs, or sector-wide data. Keep any raw product outside Git.

## Fixed independent-period test

Use quality-flagged PDCSAP flux and, when present, SAP flux; remove non-finite and nonzero-quality cadences and remove a robust low-order trend with a window longer than five days. Evaluate a Lomb–Scargle periodogram using the frequency range needed to include each candidate's pre-existing ZTF period. The recovery intervals are fixed at ±2%:

| Candidate | ZTF period | Required TESS peak interval |
|---|---:|---:|
| p490 `ZTFDR-702215100018559` | 0.740463 d | 0.725654–0.755272 d |
| p489 `ZTFDR-702215100044066` | 0.102647 d | 0.100594–0.104700 d |
| p492 `ZTFDR-743203400002775` | 1.727203 d | 1.692659–1.761747 d |

Report usable baseline, cadences, quality cuts, strongest period, peak power and amplitude. A recovery requires the strongest peak inside that candidate's interval, at least 20 days of usable baseline, and coherent folds in SAP and PDCSAP if both are available. Do not claim a tail probability outside the method's calibrated range. TESS recurrence would provide independent time-series support, not novelty or definitive source attribution; pixel blending remains a limitation.

The candidates remain unresolved, their VizieR all-catalogue checks remain incomplete, and this addendum does not authorize an ATLAS request or catalogue submission. MAST documents exact TIC-ID TESS-SPOC search and `Mast.Caom.Filtered` filter syntax at https://archive.stsci.edu/hlsp/tess-spoc/searchbytic and https://mast.stsci.edu/api/v0/_services.html.
