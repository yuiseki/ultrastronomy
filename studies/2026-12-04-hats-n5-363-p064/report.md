# ZTF DR24 HATS patch p064

## Result

The frozen `periods2` search covered 465 eligible stars in the pre-registered, non-overlapping cone centered at (RA, Dec) = (71.800°, +43.600°), radius 0.08°. Its patch threshold was `log10 FAP < -11.2865`; the cumulative threshold was `log10 FAP < -10.0` after 29,198 searched stars. Two objects were flagged and one rejected in local triage.

One unresolved periodic candidate remains: ZTFDR-702214200023124 at (71.8688049°, +43.6322327°). It has 895 ZTF r-band and 496 g-band observations; the periods agree at 1.099329 d and 1.099355 d. The r-band `log10 FAP` is -17.423 and the g-band value is -6.133. Gaia DR3 source 204603239733260160 is positionally matched at 0.065 arcsec. Pan-STARRS1 DR2 reports 57 detections and mean g/r/i magnitudes 17.115/16.564/16.285.

VSX (60 arcsec) and SIMBAD (15 arcsec) returned no matches. Targeted VizieR checks did not yield a known-variable match, but the unrestricted 5-arcsecond VizieR all-catalogue inventory was incomplete (`ok=false`, `complete=false`, zero tables). Novelty therefore remains `insufficiently_checked`; this object is not claimed as new or discovered. No independent-survey period recovery was attempted and no ATLAS request was made because the novelty gate remains incomplete.

The search read the local `[5, 0, 363]` HATS partition under the configured memory and CPU limits. It considered 2,284 r-band and 826 g-band objects in the cone before strict quality, epoch-count, and magnitude filters. Counts and measurements for both flagged objects are in `evidence/discovery-summary.json`; states are recorded in `candidates.json`.
