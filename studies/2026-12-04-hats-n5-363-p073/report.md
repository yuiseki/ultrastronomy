# HATS exploration patch p073

## Result

The frozen `periods2` search examined 155 eligible ZTF DR24 light curves in the planned cone. Two light curves crossed the sequential threshold (`log10 FAP < -10.9229`), and neither remains unresolved after catalogue screening.

- `ZTFDR-702215100021604` and `ZTFDR-1742207200017107` lie at the same coordinates and share one g-band light curve, indicating two ZTF DR24 r-band source records for the same sky source. Both were matched to the live VSX entry ZTF J044259.53+433224.2 (OID 1626475), an EW variable with a listed period of 0.3469574 d, consistent with the half-period signal near 0.17348 d.

Machine-readable measurements and screening results are in `evidence/discovery-summary.json`; state histories are in `candidates.json`. This patch adds 155 searched stars, bringing the exploration total to 32,379.

## Not verified

The VSX match short-circuited further catalogue checks. No all-catalogue VizieR novelty claim or independent-survey validation was made. No object from this patch is advanced as a new discovery.
