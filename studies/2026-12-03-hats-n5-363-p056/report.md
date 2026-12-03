# Patch p056 report

## Search

Patch `hats-n5-363-p056` searched the ZTF DR24 HATS partition `[5, 0, 363]` in a radius of 0.08 degrees centered at `(RA, Dec) = (70.250, +43.000)`. The precommitted selection required `catflags == 0`, at least 100 r-band epochs, and median r magnitude from 15.5 to 18.2. The frozen `periods2` search examined 334 eligible stars. With 26,596 cumulative trials, the sequential patch threshold was `log10(FAP) < -11.0` (full precision: `-11.0278`). Four light-curve records crossed it.

All four flags were rejected during the planned triage. Two light-curve records at the same sky position match one VSX object within 0.04 arcseconds; another matches a separate VSX object within 0.02 arcseconds. The fourth was rejected for an alias and a g-band period mismatch. Thus, the four flagged records correspond to three sky positions, all accounted for by prior catalogue matches or local rejection. No object survived. Per-record values and transitions are in `evidence/discovery-summary.json` and `candidates.json`.

## Interpretation and limits

This patch is a completed negative result for its selected stars and the frozen periodic-variable search. It provides no evidence for a new celestial object. The result does not cover other object classes or signals outside the planned search and magnitude limits.
