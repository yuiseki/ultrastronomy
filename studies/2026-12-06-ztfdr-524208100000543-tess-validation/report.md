# Independent TESS follow-up: ZTFDR-524208100000543

## Result

This follow-up was planned and pushed in commit `5ba976a` before any Gaia Archive or MAST request. The one-shot Gaia DR3 query completed (HTTP 200; one source within 60 arcsec). It found Gaia DR3 **3913555370978652672** at 0.214″ from the fixed ZTF position, with `phot_variable_flag=VARIABLE`, G=16.643 and RUWE=1.047. The near-coincident Gaia variable classification is strong evidence that this is not a previously unclassified variable-star object; it changes the novelty assessment to `prior_automated_classification`. It does not by itself identify the source of the ZTF period or establish a matching Gaia period.

MAST/TESSCut returned five available sectors. Per plan only the first and last (22 and 72) were requested; both 11×11-pixel cutouts succeeded. Raw ZIPs are stored outside Git at `$ULTRA_DATA_DIR/tesscut/p666-ZTFDR-524208100000543/`. Request times, byte counts, endpoints, response hashes, and selected sectors are in `evidence/retrieval.json`.

| Sector | Valid aperture cadences | Best period (d) | log10(FAP) | Match to 0.365138 d / half / double | Central/outer amplitude ratio | Gaia-variable separation from target |
|---:|---:|---:|---:|---:|---:|---:|
| 22 | 1,102 | 16.904858 | −53.963 | no (22.149 relative mismatch) | 0.989 | 0.011 px |
| 72 | 8,017 | 12.253897 | −300 (implementation floor) | no (15.780 relative mismatch) | 1.003 | 0.010 px |

Both sectors passed the 200-cadence floor but failed the planned period match and central-to-outer concentration criterion. The Gaia `VARIABLE` source is effectively coincident with the ZTF coordinate at TESS pixel scale, so these data cannot attribute a signal to a separate source. The fixed-frequency centroids were within 1.5 px, but with amplitude ratios near 1 they do not localize a concentrated source.

Because both sector searches failed the period screen, the preregistered single-phase injection was performed. The HATS r-band semi-amplitude at 0.365138 d was 0.090919 mag; injection at fixed phase 0.37 rad was not recovered in either sector. This one undiluted phase is only sensitivity context. Its failure is inconclusive and cannot reject a real variable signal; TESS crowding/dilution was not modeled.

## Interpretation and states

TESS did not independently recover the ZTF period under the frozen criteria. The injection also failed, so the TESS non-detection is inconclusive rather than a rejection. The Gaia DR3 match is a prior automated variability classification, which removes this object from the novelty-first follow-up priority; complete VSX, SIMBAD and unrestricted VizieR checks were not run here, and no period-level catalogue comparison was performed. The scientific support state therefore remains `unresolved`; external registration and human-action states are unchanged. This is not counted toward the five-object unknown-discovery goal.

The p666 source has 376 clean HATS r and 367 clean g measurements with matched 0.365138/0.365144 d periods. Those same-survey bands are not independent. Neither the tiny HATS FAP nor the descriptive TESS FAPs are empirically calibrated. No algorithm was changed, no extra sector or failed endpoint was retried, and no ATLAS request was made.

## Reproduction and limits

The fixed scripts are `retrieve.py`, `analyze.py`, and conditional `injection.py`; commands must use the committed plan and the 8 GiB / 400% CPU systemd scope. The first analysis invocation exposed an implementation error (`gaia_matches` was initialized after use) before writing analysis evidence. The initialization was moved ahead of the sector loop without changing any criterion; the unchanged plan was retained. The corrected analysis ran once on the same two cutouts. Evidence is compact metadata and derived values only; raw TESS data remain outside Git.

The Gaia response has one source within 60″, nearly coincident with the target; Gaia's variability flag is not a period match. Two TESS sectors and one injection phase cannot characterize all detection sensitivity, blending, or long-term variability. Full novelty remains incomplete.
