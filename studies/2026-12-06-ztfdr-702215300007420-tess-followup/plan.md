# Independent TESS follow-up of p663 survivor ZTFDR-702215300007420

## Question and prior evidence

Does an independent TESS FFI time series recover the fixed ZTF DR24 period of 4.430529 d for `ZTFDR-702215300007420`, and can the modulation be localized to its Gaia DR3 counterpart rather than the nearby VSX type-E source?

The frozen p663 record gives RA=69.8189545°, Dec=+43.1639099°, median ZTF r=15.9733, 897 clean r points at 4.430529 d (`log10 FAP=-20.767`), and 498 clean g points at 4.430535 d (`log10 FAP=-7.029`). Local alias, schedule and brighter-neighbour checks did not reject it. A VSX source at 44.874″ is a different Gaia DR3 source (type E, catalogue period 4.21752 d); p663's closest Gaia source `204707384100581888` is 0.050″ away but has `phot_variable_flag=NOT_AVAILABLE` and no Gaia epoch photometry. The 60″ VSX and 15″ SIMBAD cones found no target match. Unrestricted VizieR remains incomplete because the mirror response could not be parsed and later indicated rate limiting. This follow-up therefore tests independent signal support only and does not assert novelty.

## Locked requests and data handling

Commit this plan and all analysis/retrieval scripts before any new Gaia or TESS request.

1. Make one Gaia DR3 TAP query within 60″, retaining source ID, position, separation, G magnitude, RUWE and variability flag. It is intended to locate the already-known target match and the nearby VSX source; do not retrieve Gaia epoch data.
2. Make one official MAST TESSCut sector-availability query. Select the earliest and latest available sectors (one if only one exists, at most two) and make one 11×11-pixel SPOC FFI cutout request per selected sector. Timeout is 120 s, response cap 128 MiB, with no retry, alternate endpoint or alternate sector after a failure.
3. Save raw TESS ZIP cutouts outside Git under `$ULTRA_DATA_DIR/tesscut/p663-ZTFDR-702215300007420/`, setting `ULTRA_DATA_DIR=/home/yuiseki/Workspaces/tmp/_datasets/ultrastronomy` and `ULTRA_HATS_DIR=/home/yuiseki/Workspaces/tmp/_datasets/ultrastronomy/hats/ztf_dr24`. This keeps data in a named subdirectory of the dataset root and does not place files directly in `tmp/`. Commit only metadata, response hashes, compact Gaia matches and analysis results. Preserve the Gaia DR3 CC BY-NC 3.0 IGO attribution to ESA/Gaia DPAC.

## Frozen analysis

- Keep finite cadences with `QUALITY == 0`; use positive-flux 3×3 aperture photometry centered on the target Gaia position, convert to instrumental magnitudes, and run unchanged `periods2.best_period` separately per selected sector. A sector's period screen passes only with at least 200 valid aperture cadences and a best period within 1% of 4.430529 d, its half, or its double. Report the period and descriptive `log10(FAP)`; do not interpret that FAP as calibrated for TESS.
- At the fixed ZTF frequency, fit a linear trend plus sinusoid to every pixel. Existing amplitude localization must put the centroid within 1.5 pixels of the target, and the central-5×5 / outer-pixel median amplitude ratio must be at least 2.0. Also compare the amplitude centroid's distance to the Gaia-predicted target and the Gaia-predicted nearby VSX source. Target attribution requires the centroid at least 0.5 pixel closer to the target than to that variable neighbour. If the neighbour's Gaia position cannot be established, target attribution is unresolved.
- If any selected sector fails the period screen and the required local HATS r series is available, fit a linear trend plus sinusoid to the original HATS r series at 4.430529 d and inject one sinusoid at that semi-amplitude and fixed phase 0.37 rad into each failed sector's detrended aperture residuals at the actual valid TESS times. Use unchanged `periods2.best_period`. This single-phase, undiluted injection tests algorithmic recoverability only; it is not detection evidence.
- Independent support is eligible for review only if every selected sector passes the period screen and at least one sector passes both target localization and the neighbour-separation criterion. Otherwise keep the candidate `unresolved` and report the failed criteria. No transition to support is allowed if Gaia attribution is ambiguous or the cutouts are incomplete.

## Limits and stopped actions

This TESS study does not complete VizieR novelty and cannot make an unknown-object claim. It does not repeat VSX or SIMBAD requests, send an ATLAS request, submit to a catalogue, or alter external-registration/human-action states. A TESS non-detection without successful injection recovery is inconclusive; a detection spatially nearer the 44.874″ VSX variable is not support for the p663 target. Pixel-level localization cannot exclude every blended source.

## References

- [MAST TESSCut API](https://mast.stsci.edu/tesscut/docs/getting_started.html)
- [ESA Gaia Archive](https://gea.esac.esa.int/archive/)
- [Gaia DR3 archive data licensing](https://www.cosmos.esa.int/web/gaia/dr3-data-documentation)
