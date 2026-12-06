# Independent TESS follow-up of p670 survivor ZTFDR-524208400004042

## Question and fixed prior evidence

Test whether TESS FFI data independently recover the ZTF DR24 period near 5.785 days and whether the signal is spatially centered on the Gaia counterpart.

The frozen p670 study reports RA=177.0140076°, Dec=+10.4166985°, r=17.4633, 419 clean r epochs at 5.787146 d (`log10 FAP=-15.373`), and a clean g counterpart with 361 epochs at 5.782324 d (`log10 FAP=-2.64`). Gaia DR3 `3913188786930520064` lies 0.031″ away, G=17.5736, `phot_variable_flag=NOT_AVAILABLE`, and no Gaia epoch photometry. VSX parsing failed and SIMBAD timed out in a separate one-shot screen; unrestricted VizieR and literature searches remain incomplete. Scientific state is `unresolved`; novelty remains `insufficiently_checked`.

## Fixed data requests

1. Make one official MAST TESSCut sector-availability request centered on Gaia DR3 `3913188786930520064` at RA=177.01401539414914°, Dec=+10.41669041423491°. Timeout 120 seconds, response cap 2 MiB, no retries or alternate endpoints.
2. If sectors are returned, select the earliest and latest available sectors (one if only one is available; at most two total). Make one official 11×11-pixel TESSCut request for each selected sector, requesting SPOC FFI data. Timeout 120 seconds, cap each response at 128 MiB; no retries, alternate sectors, or archive products.
3. Save raw ZIPs only under `$ULTRA_DATA_DIR/tesscut/p670-ZTFDR-524208400004042/`, outside Git. Retain request parameters, UTC timestamps, HTTP status, byte counts, SHA-256, archive members and aggregate analysis results. Do not commit raw cutouts or pixel arrays. Use Gaia DR3 attribution to ESA/Gaia DPAC.

If the coverage request fails or returns no sectors, stop and record the bounded result. Do not query another survey in this study.

## Frozen analysis and decision criteria

For each selected sector, use finite cadences with `QUALITY == 0`; measure positive-flux 3×3 aperture photometry centered on Gaia DR3 `3913188786930520064`; search periods with unchanged `periods2.best_period`. Report cadence count, baseline, best period and descriptive FAP (not calibrated for TESS). A sector passes the period screen only with at least 200 valid aperture cadences and a best period within 1% of 5.787146 d, its half, or its double.

At the fixed frequency 1/5.787146 d, fit the existing linear-trend-plus-sinusoid pixel amplitudes and localization metrics. Spatial localization passes only if the amplitude centroid lies within 1.5 pixels of the Gaia target and the central-5×5 / outer-pixel median amplitude ratio is at least 2.0.

A result is eligible for human review of independent support only if every selected sector passes the period screen and at least one passes both spatial criteria. Any missing/incomplete product, failed screen, or ambiguous localization leaves the candidate `unresolved`. If a sector fails the period screen and the local HATS series is available, one fixed-phase (0.37 rad) injection at the fitted HATS semi-amplitude may be run at actual valid TESS timestamps, using unchanged `periods2.best_period`; that tests sensitivity only and is not detection evidence. Do not alter candidate states automatically.

## Exclusions and limits

This study does not complete novelty screening, request ATLAS forced photometry, repeat VSX/SIMBAD/VizieR calls, search literature, submit to a catalogue, or change external-registration/human-queue states. A TESS non-detection without successful sensitivity recovery is inconclusive; a matching period without pixel localization does not establish source attribution. A nominal TESS FAP is descriptive only.

## Reproducibility

Commit this plan and retrieval/analysis scripts before any MAST request or TESS pixel data read. All network and real-data commands use the resource scope in `AGENTS.md`.

References: [MAST TESSCut API](https://mast.stsci.edu/tesscut/docs/getting_started.html); [Gaia DR3 data documentation](https://www.cosmos.esa.int/web/gaia/dr3-data-documentation).
