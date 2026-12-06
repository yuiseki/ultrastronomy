# Independent validation plan for `ZTFDR-415215400005173`

## Question and prior evidence

Can an independent TESS Full Frame Image time series recover the ZTF DR24 period of `ZTFDR-415215400005173` and localize the modulation to its Gaia DR3 counterpart?

The frozen discovery record is [p656](../2026-12-06-hats-n5-10239-p656/report.md): RA=134.8708954°, Dec=−0.2834003°, median ZTF r=17.4854, 358 clean r epochs, r period 0.317774 d (`log10(FAP)=−18.744`); matched clean ZTF g has 311 epochs and period 0.317772 d. Those measurements selected the target and are not independent evidence. Local alias, brighter-neighbour and g-period checks passed. Novelty remains `insufficiently_checked` because the unrestricted VizieR all-catalogue search has not completed.

## Locked requests

1. Make one Gaia DR3 TAP sync query centered on the fixed ZTF coordinates, with 60-arcsecond radius. Retrieve source id, coordinates, separation, Gaia G/BP/RP magnitudes, RUWE, and `phot_variable_flag`. Preserve only response metadata, a SHA-256, and the small set of matching rows. A unique nearest Gaia source within 1.5 arcseconds is the provisional counterpart; if none or multiple sources are comparably close, record attribution as ambiguous.
2. Make one official MAST TESSCut sector-availability query at the same coordinates. If sectors are available, select the earliest and latest sector numbers (one sector if only one exists; no more than two). Make one 11×11-pixel SPOC FFI cutout request per selected sector, with a 120-second timeout, a 128-MiB response cap, and no retry. Stop a request on an HTTP/service/format error; do not switch endpoint or sector under this plan. Keep raw FITS ZIPs outside Git under the existing `ultrastronomy/tesscut` dataset directory; commit request metadata and hashes only.

The primary source for pixel data is [MAST TESSCut](https://mast.stsci.edu/tesscut/docs/getting_started.html), whose official API documents sector queries and FFI cutouts. The Gaia source-attribution query uses the official [ESA Gaia Archive TAP service](https://gea.esac.esa.int/tap-server/).

## Frozen analysis

- Keep finite cadences with `QUALITY == 0`, sort by time, transform positive 3×3 target-aperture flux to instrumental magnitudes, and run the repository's existing `periods2.best_period` unchanged on each sector separately. Do not interpret its white-noise FAP as calibrated TESS significance.
- The period screen passes for a sector with at least 200 valid aperture cadences and a best period within 1% of 0.317774 d, its half, or its double. Record baseline, cadence counts, period, and FAP for every sector.
- At the fixed ZTF frequency, fit a linear trend plus sinusoid independently to each pixel. The spatial screen passes when the amplitude-weighted centroid is within 1.5 TESS pixels of the Gaia counterpart's WCS pixel and the median amplitude in the central 5×5 pixels divided by the outer-pixel median is at least 2.0.
- If a sector fails to recover the period, estimate the ZTF semi-amplitude from the original p656 HATS r series by a linear-trend-plus-sinusoid fit at the fixed period. Inject a sinusoid of that fixed amplitude at the actual TESS cadences into the sector's detrended aperture residuals and rerun unchanged `periods2.best_period`. This tests sensitivity for a non-detection; failure to recover the injection makes a TESS non-detection inconclusive.
- A transition to `independently_supported` is eligible for review only if the Gaia match is unique within 1.5 arcseconds, the period screen passes in every selected sector, and the spatial screen passes in at least one. Otherwise retain `unresolved` and report which criterion failed. This test does not establish novelty or registration.

## Scope and limitations

This plan addresses source attribution and independent time-series support only. It does not repeat VizieR, SIMBAD, or VSX checks and does not request ATLAS data while the all-catalogue novelty gate is incomplete. A TESS non-detection without successful injection recovery is not rejection evidence. TESS pixels are approximately 21 arcseconds across; Gaia neighbours and pixel-level localization must be reported because blending can misattribute a signal. No catalogue submission, discovery claim, or external-registration state change is permitted.

The plan is committed before the Gaia TAP query, MAST sector query, and TESS photometry retrieval.
