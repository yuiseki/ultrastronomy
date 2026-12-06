# Exploratory TESS follow-up: remaining p670 sectors

## Question and prior evidence

The p670 ZTF DR24 signal is 5.787146 d in r (419 epochs, log10 FAP −15.373) and 5.782324 d in g (361 epochs, log10 FAP −2.64). Gaia DR3 `3913188786930520064` is positionally coincident at 0.031″ but has `phot_variable_flag=NOT_AVAILABLE` and no epoch photometry. Preregistered TESS Sectors 22 and 72 did not recover the ZTF period or pass pixel concentration; their one-phase, undiluted injections failed. The candidate remains scientifically unresolved and novelty remains insufficiently checked.

This is an exploratory continuation after seeing the S22/S72 outcomes. The earlier coverage response already lists Sectors 22, 45, 46, 49 and 72. This study will process all three previously unexamined sectors (45, 46, 49), selected as the complete remainder before reading their pixel data; no additional sector-availability request or sector substitution will be made.

## Frozen retrieval

For Gaia DR3 `3913188786930520064` at ICRS RA=177.01401539414914°, Dec=+10.41669041423491°, make exactly one official MAST TESSCut 11×11 pixel request each for Sectors 45, 46 and 49. Timeout 120 s and response cap 128 MiB per request; no retries or alternate products. Save raw ZIPs only under `$ULTRA_DATA_DIR/tesscut/p670-remaining-sectors/`, outside Git. Record request parameters, timestamp, status, bytes, SHA-256, archive members and analysis aggregates. If an individual request fails, record it and continue only with the other two fixed sectors. Do not repeat any request in this study.

## Frozen tests

Use finite `QUALITY == 0` cadences and positive-flux 3×3 aperture photometry centered on Gaia; use unchanged `periods2.best_period`. Report baseline, usable cadence count, best period and descriptive (not calibrated for TESS) FAP. Period screen passes only with at least 200 usable cadences and a best period within 1% of 5.787146 d, half, or double. Independently fit amplitudes at the fixed ZTF frequency on quality-zero images; pixel localization passes only when the amplitude centroid is within 1.5 px and the central-5×5 / outer-pixel median ratio is at least 2.0. These criteria were frozen in the prior p670 TESS plan and are reused unchanged.

If any retrieved sector fails the period screen, perform exactly one sensitivity injection in each such sector using the same 419-epoch HATS r series, fitted 0.0261236-mag semi-amplitude, fixed phase 0.37 rad, no TESS dilution, and unchanged `periods2`. Record whether the injected signal is recovered within 1%. A failed single-phase injection is inconclusive and cannot reject the ZTF signal. No threshold or algorithm changes are permitted.

## Interpretation and exclusions

Independent support remains unresolved unless every successfully retrieved fixed sector passes the period screen and at least one passes both spatial criteria. A failed/incomplete retrieval or test leaves the candidate unresolved. Because this continuation was chosen after earlier TESS results, any apparent recurrence is exploratory evidence and needs review; it does not establish novelty. Do not query VizieR/VSX/SIMBAD, request ATLAS, submit to a catalogue, or change registration/human-queue states. The previous TESS results remain intact and are not overwritten.

## Reproducibility and resources

Commit this plan and scripts before requests or reads of S45/S46/S49 pixels. All retrieval and real-data computation uses the repository's required 8 GiB memory, zero-swap and 400% CPU scope. Keep raw cutouts outside Git and cite TESS/MAST and Gaia DR3 attribution.
