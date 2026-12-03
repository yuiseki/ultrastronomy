# ZTF DR24 HATS patch p068

## Result

The frozen `periods2` search covered 483 eligible stars in the pre-registered, non-overlapping cone centered at (RA, Dec) = (71.800°, +43.400°), radius 0.08°. The sequential patch threshold was `log10 FAP < -11.355305`; the cumulative threshold was `log10 FAP < -10.0` after 30,960 searched stars. Two objects were flagged; both were rejected because their g-band periods did not match.

- ZTFDR-702214200029947 at (71.8201828°, +43.4507637°) has r-band period 1.997931 d (`log10 FAP` -22.417) and g-band period 0.109103 d (`log10 FAP` -0.647), with 860 r-band and 466 g-band observations.
- ZTFDR-702214300031479 at (71.8201904°, +43.3629074°) has r-band period 0.838865 d (`log10 FAP` -11.441) and g-band period 1.233398 d (`log10 FAP` -0.900), with 888 r-band and 491 g-band observations.

Neither object passed local two-band triage, so no external catalogue queries or independent-survey validation were attempted. This patch contributes no surviving candidates. The search used the local `[5, 0, 363]` HATS partition under the configured memory and CPU limits. It considered 1,957 r-band and 868 g-band objects in the cone before strict quality, epoch-count, and magnitude filters. Measurements are in `evidence/discovery-summary.json`; both rejected states are recorded in `candidates.json`.
