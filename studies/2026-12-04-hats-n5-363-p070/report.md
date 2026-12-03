# ZTF DR24 HATS patch p070

## Result

The frozen `periods2` search covered 419 eligible stars in the pre-registered, non-overlapping cone centered at (RA, Dec) = (71.200°, +44.200°), radius 0.08°. The sequential patch threshold was `log10 FAP < -11.318570`; the cumulative threshold was `log10 FAP < -10.0` after 31,720 searched stars. Three light curves were flagged; none survived triage.

Two flagged light curves, ZTFDR-702215100003429 and ZTFDR-743203400019194, correspond to the same sky object at about (71.1265°, +44.1434°). A live VSX entry, ZTF J044430.37+440836.2 (OID 1627015), lies 0.049 and 0.088 arcsec from their respective positions and lists a DSCT classification. The ZTF r-band period is 0.104287 d; the matched g-band period is 0.104345 d. Both light curves were rejected as already catalogued.

The third flagged object, ZTFDR-702215100040499, was rejected because its r- and g-band periods (0.615586 d and 2.643426 d) do not match. No candidate remains for external validation.

The search used the local `[5, 0, 363]` HATS partition under the configured memory and CPU limits. It considered 2,336 r-band and 666 g-band objects in the cone before strict quality, epoch-count, and magnitude filters. Measurements and catalogue responses are in `evidence/discovery-summary.json`; candidate states are recorded in `candidates.json`. The run needed a checkpointed rerun after its first 25-minute command timeout; resuming completed the unchanged plan and sample.
