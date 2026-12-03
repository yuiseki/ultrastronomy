# ZTF DR24 HATS patch p062

## Result

The frozen `periods2` search covered 283 eligible stars in the pre-registered, non-overlapping cone centered at (RA, Dec) = (70.600°, +43.200°), radius 0.08°. Its patch threshold was `log10 FAP < -11.0435`; the cumulative threshold was `log10 FAP < -10.0` after 28,289 searched stars. Eight objects were flagged and seven rejected in local/external triage.

One unresolved candidate remains: ZTFDR-702215400005503 at (70.5034637°, +43.2171135°), with 898 r-band and 495 g-band observations. The r and g periods agree at 1.147295 d and 1.147296 d; the r-band `log10 FAP` is -19.199, and the g-band periodogram gives -8.761. Pan-STARRS reports 60 detections and mean g/r/i magnitudes 17.630/16.761/16.250. A 5-arcsec Gaia DR3 cross-match identifies source 204673367959736320 (separation 0.073 arcsec).

VSX (60 arcsec) and SIMBAD (15 arcsec) returned no matches. The targeted VizieR checks returned no variability-catalogue match, but one requested table reported a query/database error and the all-catalogue inventory returned `ok=false`, `complete=false`, with zero tables. Therefore prior-report screening is incomplete (`insufficiently_checked`), and this object is not claimed as new. Independent non-ZTF period recovery has not been attempted; no ATLAS follow-up was submitted because the novelty gate is still incomplete.

The search read the local `[5, 0, 363]` HATS partition under the configured memory and CPU limits. It considered 1,784 r-band and 480 g-band objects in the cone before strict quality, epoch-count, and magnitude filters. Counts and measurements are recorded in `evidence/discovery-summary.json`; all eight flagged-object states are in `candidates.json`.
