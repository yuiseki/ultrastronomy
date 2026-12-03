# ZTF DR24 HATS patch p069

## Result

The frozen `periods2` search covered 341 eligible stars in the pre-registered, non-overlapping cone centered at (RA, Dec) = (71.000°, +43.800°), radius 0.08°. The sequential patch threshold was `log10 FAP < -11.216702`; the cumulative threshold was `log10 FAP < -10.0` after 31,301 searched stars. Three objects were flagged; one was rejected as alias-like and one for a mismatched g-band period.

One unresolved periodic candidate remains: ZTFDR-702215100012577 at (70.8996429°, +43.8314133°), with 898 r-band and 479 g-band observations. The periods agree at 1.647834 d and 1.647844 d; the r- and g-band `log10 FAP` values are -24.355 and -7.805. Gaia DR3 source 204750608648464384 is positionally matched at 0.068 arcsec (RUWE 0.958). Pan-STARRS1 DR2 reports 71 detections and mean g/r/i magnitudes 19.024/17.920/17.279.

VSX (60 arcsec) and SIMBAD (15 arcsec) returned no matches. The unrestricted 5-arcsecond VizieR all-catalogue inventory was incomplete (`ok=false`, `complete=false`, zero tables), so novelty remains `insufficiently_checked`. This object is not claimed as new or discovered. No independent-survey period recovery was attempted and no ATLAS request was made because the novelty gate remains incomplete.

The search used the local `[5, 0, 363]` HATS partition under the configured memory and CPU limits. It considered 1,707 r-band and 480 g-band objects in the cone before strict quality, epoch-count, and magnitude filters. Measurements and catalogue responses are in `evidence/discovery-summary.json`; states are recorded in `candidates.json`.
