# Pre-registered Gaia-ID TGLC query addendum

The earlier exact-TIC TESS-SPOC and exact-TIC TGLC metadata queries returned no rows. MAST's TGLC access documentation explicitly supports searching by Gaia DR3 ID through the Observation ID field using `hlsp_tglc%<gaia-id>%`. This is a distinct, documented lookup route and is authorized once for the primary Gaia match from p502: `1071026378173452672`.

## Fixed request

- Service: `Mast.Caom.Filtered` at the official MAST API.
- Filters: `obs_id` free-text wildcard `hlsp_tglc%1071026378173452672%`; `provenance_name=TGLC`.
- Requested columns: `obs_id`, `obs_collection`, `provenance_name`, `target_name`, `sequence_number`, `t_min`, `t_max`, `s_ra`, `s_dec`.
- One request only. If it errors or returns no rows, stop this TGLC route. If rows exist, one product-metadata request is authorized for those returned observation IDs. At most one individual PSF light curve for one sector may be retrieved, only if its listed size is at most 128 MiB. No bulk lists, FFIs, or retries.
- Any retrieved light curve is evaluated using the already frozen period window and baseline rule in `plan.md`. Raw data stay outside Git; record request parameters, UTC timestamp, status, row count, response byte count and SHA-256, plus product identifiers/size and derived measurements only.
- A match can corroborate periodic variability independently, but does not by itself settle source attribution or novelty. An empty result is not evidence of no TESS coverage.

The route and stopping rules are registered before the query. Documentation: MAST TGLC states that Observation ID searches can use `hlsp_tglc%<gaiaid>%` and describes Gaia DR3-informed PSF light curves (https://archive.stsci.edu/hlsp/tglc); MAST API filter syntax documents `freeText` wildcards on `Mast.Caom.Filtered` (https://mast.stsci.edu/api/v0/_services.html).
