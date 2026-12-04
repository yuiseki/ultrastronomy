# HATS exploration patch p089

## Result

The frozen `periods2` search examined 681 eligible ZTF DR24 light curves in the planned cone. The patch threshold was `log10 FAP < -11.737`; 583 objects crossed it. Local and catalogue triage rejected 582. One object remains unresolved: `ZTFDR-488208100004459` at `(RA, Dec) = (285.843811°, +4.329688°)`, with an r-band period of `0.825356 d` and `log10 FAP = -14.538`. Its g-band period is `0.825863 d` (513 points), matching the r-band period, although the g-band periodogram FAP is only `-0.953`.

The surviving object passes the cumulative threshold (`log10 FAP < -10`). Live VSX and SIMBAD cone searches found no entry. The targeted variability catalogue queries also found no entry, but one Gaia variability table query returned an error and the unrestricted 5-arcsecond VizieR catalogue inventory did not complete. Its prior-literature status is therefore `insufficiently_checked`; it is not counted as a novelty candidate or a discovery. No ATLAS validation was requested because the required catalogue novelty check is incomplete.

The search adds 681 stars to the cumulative total of 34,742. The complete per-object evidence is in `evidence/discovery-summary.json`; `candidates.json` preserves the candidate's unresolved state.

## Not verified

The object has not been checked against a complete VizieR inventory or independently recovered in a non-ZTF time series. No discovery or novelty claim is made.
