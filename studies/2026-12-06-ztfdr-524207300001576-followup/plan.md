# Follow-up plan for HATS p694 survivor `ZTFDR-524207300001576`

## Purpose and epistemic status

The candidate was already selected in HATS patch p694. Its ZTF values are known before this plan: r-band period 5.562323 d (`log10(FAP)=-13.965`, 412 points, median r=15.9174); g-band period 5.560812 d (`log10(FAP)=-7.935`, 329 points, harmonic match). The HATS run used `ULTRA_OFFLINE=1`, so its live VSX, SIMBAD, VizieR and Pan-STARRS checks were skipped. This is a prospective follow-up of a preselected survivor, not a blind or confirmatory search of the sky.

The fixed ZTF position is `(RA, Dec)=(178.2987976°, +10.6622038°)`. Gaia DR3 identity is not yet established. This study makes no novelty claim and does not alter the p694 historical record.

## Frozen bounded checks

1. Make one live VSX positional query within 60 arcsec and one SIMBAD query within 15 arcsec. Record only response status, match count and minimum relevant identifiers/classifications. No retries.
2. Make one Gaia DR3 Archive cone query within 30 arcsec and retain source IDs, separations, G magnitudes and astrometry for sources within 5 arcsec of the fixed ZTF position. Use the nearest plausible counterpart only if the result supports a unique match; otherwise preserve the ambiguity.
3. Make one MAST observation-metadata query for TESS coverage at the fixed position. Do not request data if no public TESS FFI sector covers the position for a baseline of at least 20 days. If eligible sectors exist, choose the single sector with the most quality-zero cadences and retrieve only one 11×11-pixel cutout centered on the candidate; do not fetch full-frame images or other sectors.
4. If a TESS cutout is obtained, retain only finite `QUALITY == 0` cadences with positive background-subtracted flux and uncertainty. Map the fixed ZTF coordinate through the FITS WCS and use the fixed 3×3 target-pixel aperture; subtract nine times the median flux of the outermost 11×11-pixel border from each aperture sum. Convert positive flux to relative magnitude and use the frozen `periods2` search unchanged. Report the blind best period, nominal FAP, cadence, and baseline. TESS recurrence passes only if the baseline is at least 20 days, at least 50 points remain, the blind best period matches 5.562323 d or its half/double within 1%, and `log10(FAP)<-3`. At that locked frequency, localization passes only if the central 5×5 amplitude-weighted centroid lies within 1.5 pixels of the WCS target and the central-to-outer median pixel-amplitude ratio is at least 2.0. Treat the nominal FAP as descriptive, not empirically calibrated. Before interpreting a non-detection, compute the p694 r-band peak-to-peak amplitude as the 95th minus 5th percentile of the phased observations at 5.562323 d; inject one sinusoid with that fixed amplitude and period at phase 0.0 at the first retained TESS cadence, then rerun the unchanged search. If that single sensitivity check does not recover the injected period within 1%, any TESS non-detection is inconclusive. No period, injection phase, or aperture tuning after inspecting the result.
5. Do not call VizieR while the documented degraded-service condition remains unchanged. Its all-catalogue requirement stays incomplete; targeted tables or other catalogues cannot substitute for it. Do not submit an ATLAS request under the current novelty gate, even though an ATLAS token and general approval exist.

## State transition rules

- A prior variable or period record from VSX or SIMBAD is recorded as a prior report; it lowers novelty priority but does not rewrite the HATS result.
- A unique Gaia counterpart with TESS meeting every blind period, significance, recurrence, localization and sensitivity condition may advance scientific support to `independently_supported`; otherwise retain `unresolved` and explain the specific failure or sensitivity limit.
- No outcome from this study can set novelty to `not_found_in_searched_catalogues`, external registration to a submitted or accepted state, or human queue to completed. VizieR remains a separate required gate, and only a person submits to VSX.

## Resource, provenance and stopping limits

- At most four metadata/catalogue requests (one each for VSX, SIMBAD, Gaia DR3, and MAST) and one TESSCut request for one sector; no retries or alternate endpoints.
- No ATLAS request, VSX submission, account creation, or candidate promotion to `externally_confirmed`.
- Execute real-data reads under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% --`.
- Record UTC time, endpoint, query parameters, status, response size/hash where available, product identity, cadence, data span, and code/configuration hashes. Do not commit raw external catalogue responses.
- Any failed or incomplete service response is a failed check, not a zero-match result. Stop that route and continue only with other planned work.

This plan is committed before any live catalogue or TESS data request.
