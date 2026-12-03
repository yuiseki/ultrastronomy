# HATS exploration patch p072

## Result

The frozen `periods2` search examined 271 eligible ZTF DR24 light curves in the planned cone. Five objects crossed the sequential threshold (`log10 FAP < -11.1536`); zero remained unresolved after local triage and catalogue checks.

- `ZTFDR-702215200023920`: rejected as already listed in live VSX (OID 1625476); r/g periods agree near 1.2659 d.
- `ZTFDR-702215200021402`: rejected as already listed in live VSX (OID 3023258); r/g periods agree near 3.3486 d.
- `ZTFDR-702215200023502`: rejected for an alias/schedule concern and mismatched g-band period.
- `ZTFDR-702215200034057`: rejected because the g-band period is not significant and does not match the r-band period.
- `ZTFDR-702215200023985`: rejected for an alias/schedule concern.

The full machine-readable measurements and triage evidence are in `evidence/discovery-summary.json`; object state histories are in `candidates.json`. The patch adds 271 searched stars, bringing the exploration total to 32,224.

## Not verified

No independent-survey validation was planned or performed. No object from this patch is advanced as a candidate or as a new discovery. The two catalogue matches were short-circuited after the live VSX match; this patch makes no all-catalogue VizieR novelty claim.
