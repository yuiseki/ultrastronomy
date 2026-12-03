# ZTF DR24 HATS patch p067

## Result

The frozen `periods2` search covered 396 eligible stars in the pre-registered, non-overlapping cone centered at (RA, Dec) = (71.400°, +43.000°), radius 0.08°. The sequential patch threshold was `log10 FAP < -11.3`; the cumulative threshold was `log10 FAP < -10.0` after 30,477 searched stars. Four objects were flagged and three were rejected because their g-band periods did not match.

One unresolved periodic candidate remains: ZTFDR-702215400011501 at (71.4699402°, +43.0405502°), with 898 r-band and 495 g-band observations. The periods agree at 2.140360 d and 2.140364 d; the r- and g-band `log10 FAP` values are -51.739 and -12.556. Gaia DR3 source 204515828556892160 is positionally matched at 0.062 arcsec (RUWE 0.958). Pan-STARRS1 DR2 reports 64 detections and mean g/r/i magnitudes 16.387/15.907/15.703.

VSX (60 arcsec) and SIMBAD (15 arcsec) returned no matches. The unrestricted 5-arcsecond VizieR all-catalogue inventory was incomplete (`ok=false`, `complete=false`, zero tables); therefore novelty remains `insufficiently_checked`. The object is not claimed as new or discovered. No independent-survey period recovery was attempted and no ATLAS request was made because the novelty gate remains incomplete.

The search used the local `[5, 0, 363]` HATS partition under the configured memory and CPU limits. It considered 2,119 r-band and 634 g-band objects in the cone before strict quality, epoch-count, and magnitude filters. Measurements and catalogue responses are in `evidence/discovery-summary.json`; candidate states are recorded in `candidates.json`.
