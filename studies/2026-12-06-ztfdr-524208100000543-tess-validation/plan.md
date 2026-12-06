# Independent TESS follow-up: ZTFDR-524208100000543

## Question and pre-existing candidate

Can independent TESS photometry recover the ZTF period signal at the position of `ZTFDR-524208100000543` (RA 177.4467468°, Dec +11.6141768°), first flagged in HATS patch p666? The frozen HATS result is 376 clean r points at 0.365138 d and 367 clean g points at 0.365144 d. This is a candidate lead with incomplete novelty checks, not a discovery. The plan is being committed before any Gaia Archive or MAST request and before reading TESS data.

## Bounded retrieval

- Make one Gaia DR3 cone query, radius 60 arcsec, returning at most 100 sources with position, separation, G magnitude, RUWE and `phot_variable_flag`; retain compact rows only. This checks identity context and Gaia's prior variability flag, not catalogue novelty.
- Make one MAST TESSCut sector-availability query at the fixed coordinates. If sectors are returned, select only the earliest and latest distinct sectors, at most two, and make one 11×11-pixel cutout request per selected sector. Do not retry failed endpoints in this study.
- Each response is capped at 2 MiB for metadata and 128 MiB per cutout, with a 120-second timeout. Save raw cutout ZIPs only beneath the configured `ULTRA_DATA_DIR/tesscut/p666-ZTFDR-524208100000543`; commit hashes and compact metadata, not raw photometry. A failed or missing cutout is an incomplete validation, not a negative detection.

## Frozen analysis and decision rules

- Use `QUALITY == 0`, finite-time cadences and positive flux in a 3×3 aperture centered on the fixed target coordinates. Do not detrend or mask frequencies beyond existing `periods2` behavior. Run the unchanged `periods2.best_period` separately for each selected sector.
- A sector period screen passes only with at least 200 valid aperture cadences and best period within 1% of 0.365138 d, its half, or its double. Report period and FAP descriptively; TESS FAP is not calibrated here.
- At the fixed target frequency, use the existing per-pixel amplitude localization. A sector localizes to the target only if the amplitude centroid is within 1.5 pixels and central-5×5 / outer-pixel median amplitude ratio is at least 2.0. Compare this centroid with the TESS-pixel positions of Gaia DR3 neighbours flagged `VARIABLE`; if any such neighbour is within 1 pixel of the target, source attribution remains unresolved. This comparison cannot exclude unflagged or unresolved blends.
- If any selected sector fails the period screen and the corresponding HATS r series is present, run one fixed-phase (0.37 rad) injection at the HATS fitted semi-amplitude into that sector's detrended valid TESS aperture residuals at actual timestamps, then rerun unchanged `periods2.best_period`. Injection recovery is sensitivity context only, not detection evidence. Do not run injections if all selected sectors pass.
- Independent support is eligible for review only if every selected sector passes the period screen, at least one passes target localization, and no Gaia-flagged variable neighbour triggers the 1-pixel ambiguity rule. Otherwise the state remains `unresolved`; absence of TESS coverage or incomplete retrieval is inconclusive.

## Actions deliberately out of scope

This study does not query VSX, SIMBAD or VizieR, so novelty stays `insufficiently_checked`; it does not request ATLAS, submit to any catalogue, or alter external-registration or human-queue states. No algorithm or threshold is changed. Even a clean TESS recurrence alone cannot establish that the source is unknown or resolve every blend.

## Reproducibility and data stewardship

The fixed retrieval and analysis scripts are `retrieve.py`, `analyze.py`, and the conditional `injection.py`. Run each network or real-data command inside `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- ...`. Record UTC time, endpoint, status, byte count, SHA-256, selected sectors, raw-data-relative paths and software versions. Do not put raw TESS data in Git. Attribute Gaia DR3 data to ESA/Gaia DPAC under its published terms.

References: [MAST TESSCut API](https://mast.stsci.edu/tesscut/docs/getting_started.html); [ESA Gaia DR3 documentation](https://www.cosmos.esa.int/web/gaia/dr3-data-documentation).
