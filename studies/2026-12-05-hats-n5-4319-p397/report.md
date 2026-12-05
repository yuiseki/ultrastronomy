# Exploratory HATS patch p397

**Outcome:** no objects crossed the predeclared statistical threshold in this cone.

The plan was committed as `31f6237` before reading target light curves. The frozen `periods2` v2 search used the existing ZTF DR24 HATS Npix 4319 partition at RA 5.046110°, Dec −5.394200°, radius 0.08°.

The cone contained 313 r-band and 42 g-band light curves. Thirteen r-band sources met the declared cuts and were searched; none crossed the patch threshold (`log10 FAP < −11.3126`). There were no flags, candidates, novelty checks, or independent validation requests. The registry now contains 397 patches and 53,442 eligible light-curve searches, not unique sources.

The partition was reused locally without downloading data. The manifest records its relative path, size and SHA-256. The selection was informed by past eligible-search yields, so the screen is exploratory and selection-biased; it cannot estimate all-sky variability rates.
