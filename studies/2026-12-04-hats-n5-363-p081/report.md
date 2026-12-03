# HATS exploration patch p081

## Result

The frozen `periods2` search examined 155 eligible ZTF DR24 light curves in the planned cone. Two objects crossed the sequential threshold (`log10 FAP < -11.0126`); both were rejected.

- `ZTFDR-702215100015186` matched the live VSX entry ZTF J044450.60+434454.1 (OID 1627109), so it is already catalogued.
- `ZTFDR-702215100031528` was rejected for a local alias/schedule concern and a mismatched, non-significant g-band period (0.612798 d; `log10 FAP = -0.209`).

Detailed measurements and checks are in `evidence/discovery-summary.json`; object histories are in `candidates.json`. This patch adds 155 searched stars, bringing the exploration total to 33,517.

## Not verified

No independent-survey validation or new-object claim is made. The locally rejected second object's novelty was not checked.
