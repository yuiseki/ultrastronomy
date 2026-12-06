# Exploratory HATS patch p674 result

The preregistered 0.28° cone centered at RA 156.90°, Dec +10.50° in local HATS NESTED pixel `[5,0,6896]` contained 2,950 r-band and 462 g-band rows. The locked clean-r selection yielded 230 eligible curves. One crossed the unchanged sequential threshold `log10(FAP) < −13.018403` (k=673, n=230), but it failed the pre-existing clean g-band period-match check:

| ZTF DR24 object | r period (d) | r log10(FAP) | g period (d) | g log10(FAP) | Triage result |
|---|---:|---:|---:|---:|---|
| `ZTFDR-521207400003333` | 1.348279 | −15.244 | 2.733332 | −0.222 | g-band period mismatch |

The source is rejected by the locked local rule. No catalogue or independent-survey requests were made (`ULTRA_OFFLINE=1`); novelty and registration were not assessed. The r-band flag alone is not a supported candidate or a discovery claim.

The run took 931.7 s inside the required 8 GiB / 400% CPU scope and used only the existing local partition. The canonical registry now records 61,150 eligible light-curve searches over 673 completed patches; unique-source counts are not stored. This geometry-selected cone is not a random sample. It cannot calibrate the FAP or support generalization to the sky. The fixed plan and script were committed before opening the data as `36d46e0`; compact results are in `evidence/discovery-summary.json` and `candidates.json`.
