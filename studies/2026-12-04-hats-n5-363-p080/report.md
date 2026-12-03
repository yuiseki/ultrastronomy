# HATS exploration patch p080

## Result

The frozen `periods2` search examined 225 eligible ZTF DR24 light curves in the planned cone. Two crossed the sequential threshold (`log10 FAP < -11.1638`); neither remains unresolved.

- `ZTFDR-702215400003727` was rejected as already represented by a live VSX match (Gaia DR3 204489818235099776, VSX OID 3032997). Its r/g periods agree near 0.81486 d.
- `ZTFDR-702215400036833` was rejected because its g-band period (2.622335 d, `log10 FAP = -2.92`) does not match its r-band period (1.616223 d).

Measurements and triage are in `evidence/discovery-summary.json`; state histories are in `candidates.json`. This patch adds 225 searched stars, bringing the exploration total to 33,362.

## Not verified

The locally rejected second object's novelty was not checked. No independent-survey validation or discovery claim is made.
