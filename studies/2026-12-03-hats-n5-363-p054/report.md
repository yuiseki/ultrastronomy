# Patch p054 report

## Search

Patch `hats-n5-363-p054` searched the ZTF DR24 HATS partition `[5, 0, 363]` in a radius of 0.08 degrees centered at `(RA, Dec) = (70.600, +43.600)`. The precommitted selection required `catflags == 0`, at least 100 r-band epochs, and median r magnitude from 15.5 to 18.2. The frozen `periods2` search examined 386 eligible stars. With 25,974 cumulative trials, the sequential patch threshold was `log10(FAP) < -11.0593`; four objects crossed it.

Three flags were rejected in local or catalogue triage: one for a missing/mismatched g-band period, one reported by Heinze et al. (2018) ATLAS, and one for a missing/mismatched g-band period. The complete per-object results are in `evidence/discovery-summary.json` and the state transitions in `candidates.json`.

## Remaining object

`ZTFDR-702215100018803` (Gaia DR3 `204744526976104192`; RA 70.4993668, Dec +43.6250381) remains `unresolved`. Its ZTF r-band period is 0.909559 days (`log10 FAP = -11.948`, 898 epochs). The matched g-band light curve has a period of 0.90945 days (494 epochs), but its period significance is weaker (`log10 FAP = -1.29`). No local alias, brighter-neighbour, or period-match rejection was triggered.

Live VSX (60 arcseconds) and SIMBAD (15 arcseconds) returned no matches. The targeted VizieR catalogues returned no variability match; the VizieR `I/358/vrmod` request errored, and the unrestricted 5-arcsecond all-catalogue inventory did not complete. Pan-STARRS1 returned one detection. Gaia DR3 has a positional match at 0.084 arcseconds and reports `VarFlag=NOT_AVAILABLE`. These checks do not establish novelty; the novelty state is `insufficiently_checked`. No independent non-ZTF period recovery was performed, and no ATLAS request was made.

## Interpretation and limits

This patch contributes one unresolved periodic-variable candidate to follow-up, not a confirmed new object. The ZTF g-band period agreement is a useful consistency check but is not independent-survey validation. The incomplete all-catalogue search prevents a claim that the object is unreported, and the independent time-series check remains outstanding.
