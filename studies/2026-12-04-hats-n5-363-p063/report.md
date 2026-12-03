# ZTF DR24 HATS patch p063

## Result

The frozen `periods2` search covered 444 eligible stars in the pre-registered, non-overlapping cone centered at (RA, Dec) = (72.200°, +44.000°), radius 0.08°. The patch threshold was `log10 FAP < -11.2529`; the cumulative threshold was `log10 FAP < -10.0` after 28,733 searched stars. Four objects were flagged and two rejected in local triage.

Two unresolved periodic candidates remain:

| ZTF DR24 object | Gaia DR3 source | Position (ICRS) | r period | r `log10 FAP` | ZTF r/g epochs | g period |
|---|---|---|---:|---:|---:|---:|
| `ZTFDR-702214200010210` | `204628494138201344` | (72.1291656°, +43.9765663°) | 0.284734 d | -71.060 | 895 / 496 | 0.284732 d |
| `ZTFDR-702214200010408` | `204625543500210688` | (72.1432419°, +43.9707909°) | 0.117440 d | -32.149 | 894 / 496 | 0.117440 d |

Both have matched periods in ZTF r and g, and Gaia DR3 positional counterparts at 0.057 and 0.070 arcsec. Pan-STARRS1 DR2 reports 60 and 67 detections respectively. VSX (60 arcsec) and SIMBAD (15 arcsec) returned no matches for either object. The targeted VizieR checks did not report a known-variable match, but the unrestricted 5-arcsecond VizieR all-catalogue inventory was incomplete (`ok=false`, `complete=false`, zero tables) for both. Their novelty status therefore remains `insufficiently_checked`; neither is described as new or discovered. No independent-survey period recovery was attempted and no ATLAS request was made because the novelty gate remains incomplete.

The search read the local `[5, 0, 363]` HATS partition under the configured memory and CPU limits. It considered 2,061 r-band and 764 g-band objects in the cone before strict quality, epoch-count, and magnitude filters. Counts and measurements for all four flagged objects are in `evidence/discovery-summary.json`; states are recorded in `candidates.json`.
