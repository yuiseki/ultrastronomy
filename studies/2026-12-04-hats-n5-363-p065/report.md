# ZTF DR24 HATS patch p065

## Result

The frozen `periods2` search covered 494 eligible stars in the pre-registered, non-overlapping cone centered at (RA, Dec) = (72.400°, +43.400°), radius 0.08°. The sequential patch threshold was `log10 FAP < -11.326184`; the cumulative threshold was `log10 FAP < -10.0` after 29,692 searched stars. Three objects were flagged; one was rejected in local triage.

Two unresolved periodic candidates remain:

- ZTFDR-702214300000918 at (72.3246231°, +43.3698158°), with 891 r-band and 486 g-band observations. The periods agree at 5.688052 d and 5.687974 d; their `log10 FAP` values are -17.174 and -9.453. Gaia DR3 source 204540498850066688 is positionally matched at 0.055 arcsec (RUWE 0.985). Pan-STARRS1 DR2 returned one detection and no usable g/i mean magnitude; its r mean is 21.098.
- ZTFDR-702214300000055 at (72.3103943°, +43.3945847°), with 820 r-band and 435 g-band observations. The periods agree at 7.543248 d and 7.550157 d; their `log10 FAP` values are -16.435 and -4.608. Gaia DR3 source 204540464490405120 is positionally matched at 0.050 arcsec (RUWE 1.483). Pan-STARRS1 DR2 returned one detection, with g mean 20.685 and no usable r/i mean magnitude.

VSX (60 arcsec) and SIMBAD (15 arcsec) returned no matches for either object. The targeted VizieR table queries did not return known-variable matches, but one targeted table query returned a database error and, critically, the unrestricted 5-arcsecond VizieR all-catalogue inventory was incomplete (`ok=false`, `complete=false`, zero tables). Novelty therefore remains `insufficiently_checked`; neither object is claimed as new or discovered. No independent-survey period recovery was attempted and no ATLAS request was made because the novelty gate remains incomplete.

The third flagged object, ZTFDR-702214300000528, was rejected because its r/g periods (84.625762 d and 0.496203 d) do not match. The search used the local `[5, 0, 363]` HATS partition under the configured memory and CPU limits. It considered 2,034 r-band and 954 g-band objects in the cone before strict quality, epoch-count, and magnitude filters. All flagged-object measurements and catalogue responses are recorded in `evidence/discovery-summary.json`; states are recorded in `candidates.json`.
