# HATS exploration patch p088

## Result

The frozen `periods2` search examined 3 eligible ZTF DR24 light curves in the planned cone. One object crossed the sequential threshold (`log10 FAP < -9.371`), but was rejected by the planned local checks: its 0.199563 d period is flagged as a schedule alias, and the g-band period check did not match. No unresolved candidates remain. This patch adds 3 searched stars, bringing the exploration total to 34,061.

The object ID, period, and rejection evidence are in `evidence/discovery-summary.json` and `candidates.json`.

## Not verified

No catalogue novelty check or independent-survey validation was applicable after the local rejection. No discovery or novelty claim is made.
