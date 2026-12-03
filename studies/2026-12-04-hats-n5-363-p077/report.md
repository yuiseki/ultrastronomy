# HATS exploration patch p077

## Result

The frozen `periods2` search examined 144 eligible ZTF DR24 light curves in the planned cone. Five crossed the sequential threshold (`log10 FAP < -10.9369`); all five light-curve records matched existing live VSX entries and were rejected as already catalogued. The records include two ZTF r-band light curves at the same coordinates, both matching VSX OID 1626627. The other matches are VSX OIDs 1626597, 1626562, and 3029914.

The detailed periods, cross-band measurements, coordinates, and match separations are in `evidence/discovery-summary.json`; the state history for each record is in `candidates.json`. This patch adds 144 searched stars, bringing the exploration total to 32,821.

## Not verified

Catalogue checks short-circuited on the VSX matches. No all-catalogue VizieR novelty claim or independent-survey validation was made. No object from this patch is advanced as a new discovery.
