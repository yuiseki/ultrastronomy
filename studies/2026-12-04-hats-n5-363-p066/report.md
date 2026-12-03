# ZTF DR24 HATS patch p066

## Result

The frozen `periods2` search covered 389 eligible stars in the pre-registered, non-overlapping cone centered at (RA, Dec) = (71.200°, +42.600°), radius 0.08°. The sequential patch threshold was `log10 FAP < -11.2`; the cumulative threshold was `log10 FAP < -10.0` after 30,081 searched stars. Two objects were flagged; one was rejected after a live VSX match.

One unresolved periodic candidate remains: ZTFDR-702215400023620 at (71.2262878°, +42.6738815°), with 892 r-band and 477 g-band observations. The periods agree at 0.711801 d and 0.711802 d; the r- and g-band `log10 FAP` values are -67.049 and -10.429. Gaia DR3 source 204402578858382720 is positionally matched at 0.044 arcsec (RUWE 1.032). Pan-STARRS1 DR2 returned one detection and no usable mean magnitude in r or i; its g mean is 21.455.

VSX (60 arcsec) and SIMBAD (15 arcsec) returned no matches. The targeted VizieR checks did not return a known-variable match, but one targeted table query returned a database error and the unrestricted 5-arcsecond VizieR all-catalogue inventory was incomplete (`ok=false`, `complete=false`, zero tables). Novelty therefore remains `insufficiently_checked`; this object is not claimed as new or discovered. No independent-survey period recovery was attempted and no ATLAS request was made because the novelty gate remains incomplete.

The second flagged object, ZTFDR-702215400025358, was rejected: a live VSX entry, ZTF J044450.70+423721.4 (OID 1627110), lies 0.061 arcsec away and lists an EW period of 0.8440482 d. The search used the local `[5, 0, 363]` HATS partition under the configured memory and CPU limits. It considered 1,910 r-band and 599 g-band objects in the cone before strict quality, epoch-count, and magnitude filters. Measurements and catalogue responses are in `evidence/discovery-summary.json`; states are recorded in `candidates.json`.
