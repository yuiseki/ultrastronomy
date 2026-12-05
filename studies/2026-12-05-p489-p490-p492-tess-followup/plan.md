# Pre-registered independent TESS metadata follow-up: p489, p490, p492

- **Date:** 2026-12-05.
- **Mode:** confirmatory metadata triage of three exploratory ZTF candidates. Candidate selection and ranking are based only on already committed ZTF/catalogue evidence; no MAST products have been read for these targets.

## Fixed candidates and ranking

1. `ZTFDR-702215100018559` (p490), Gaia DR3 `204779784365334528`, TIC `391490272`: ZTF r/g periods 0.740463/0.740496 d; 897/496 epochs; r/g `log10(FAP)` −20.501/−4.894; TIC Tmag 15.485; Gaia match 0.065 arcsec. Rank first by the existing two-band signal and TIC brightness.
2. `ZTFDR-702215100044066` (p489), Gaia DR3 `204768441352883968`, TIC `391255162`: r/g periods 0.102647/0.102648 d; 897/495 epochs; r/g `log10(FAP)` −12.858/−5.627; TIC Tmag 15.374; Gaia match 0.082 arcsec. Rank second; review short-period alias and nearby-source attribution carefully.
3. `ZTFDR-743203400002775` (p492), Gaia DR3 `204904574637476096`, TIC `391706127`: r/g periods 1.727203/1.727412 d; 808/486 epochs; r/g `log10(FAP)` −15.578/−3.203; TIC Tmag 16.508; Gaia match 0.148 arcsec. Rank third due lower expected TGLC precision at the catalogue's stated approximate 16th-magnitude limit.

All three remain unresolved. Their targeted VSX/SIMBAD queries found no match in the recorded radii, but the unrestricted VizieR inventory was incomplete due a service/database error; novelty is `insufficiently_checked`, and no ATLAS request is authorized. This study does not promote candidates.

## Bounded MAST request budget

After this plan is committed, make at most one `Mast.Caom.Filtered` query to the official MAST API for `provenance_name=TGLC` and exact target names `[391490272, 391255162, 391706127]`. Request only observation identifier, target name, sector/sequence, time bounds, and sky position. Record timestamp, filters, HTTP/service status, row count, response byte count and SHA-256; do not retain raw response rows in Git.

If no exact TIC-ID TGLC product is returned, stop this route and report metadata availability as unconfirmed; do not retry through the Gaia-ID pattern already attempted for p502, do not infer no sky coverage, and do not fetch target lists or FFIs. If observations are returned, one `Mast.Caom.Products` metadata query is allowed for only those observation IDs; record product type, individual size and URL identifier, without fetching data. Retrieve at most one individual PSF light curve, preferring the fixed ranking above, only if a single-sector product is ≤128 MiB and offers ≥20 days of usable baseline. No product request is made otherwise. Keep any raw file outside Git.

For a retrieved light curve, use the frozen independent-period rule in `studies/2026-12-05-p502-independent-followup/plan.md`, centered on that candidate's pre-existing ZTF period with ±2% tolerance, and state whether its ≥20-day baseline requirement is met. A signal supports independent time-series recurrence but not novelty or source attribution on its own. TGLC's Gaia-informed PSF deblending may help attribution but remains subject to crowding and pipeline limitations.

References: [MAST TGLC products and TIC-ID search](https://archive.stsci.edu/hlsp/tglc), [MAST API service/filter definitions](https://mast.stsci.edu/api/v0/_services.html).
