# Exploratory HATS patch p398

**Outcome:** no objects crossed the predeclared statistical threshold in this cone.

The plan was committed as `405424a` before reading target light curves. The frozen `periods2` v2 search used the existing ZTF DR24 HATS Npix 4319 partition at RA 5.096110°, Dec −6.594200°, radius 0.08°.

The cone contained 172 r-band and 38 g-band light curves. Seven r-band sources met the declared cuts and were searched; none crossed the patch threshold (`log10 FAP < −11.0460`). There were no flags, candidates, novelty checks, or independent validation requests. The registry now contains 398 patches and 53,449 eligible light-curve searches; this is not a unique-source count.

The partition was reused locally without downloading data. Its relative path, size and SHA-256 are in the input manifest. Selection used prior median eligible-search yield and geometry, so the result is exploratory and selection-biased rather than an all-sky estimate.
