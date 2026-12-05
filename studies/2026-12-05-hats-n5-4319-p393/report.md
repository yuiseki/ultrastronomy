# Exploratory HATS patch p393

**Outcome:** no objects crossed the predeclared statistical threshold in this cone.

The plan was committed as `553e0ed` before reading the target light curves. The frozen `periods2` v2 pipeline queried the existing ZTF DR24 HATS Npix 4319 partition at RA 4.696110°, Dec −6.244200°, radius 0.08°.

The cone contained 557 r-band and 75 g-band light curves. Thirty-six r-band sources met the declared cuts and were searched. None crossed the patch threshold (`log10 FAP < −11.7462`). There were no flags, candidates, novelty checks, or independent validation requests. The registry now contains 393 patches and 53,400 eligible light-curve searches; a unique count of all searched sources is not stored.

The HATS partition was reused locally without a download. Its dataset-relative path, size, and SHA-256 are recorded in `evidence/input-manifest.json`. Reproduction uses the frozen script and existing cache. Selection ranked partitions by the median past eligible-search yield and tested geometry-only grid locations in that order; the higher-ranked Npix 363, 7831, 7605, 5025, and 7832 had no clear location under the fixed rule. This is a yield-informed, selection-biased screen, not a random sky sample, and cannot estimate the all-sky variable-star population.
