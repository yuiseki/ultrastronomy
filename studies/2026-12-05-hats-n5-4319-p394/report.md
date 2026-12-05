# Exploratory HATS patch p394

**Outcome:** no objects crossed the predeclared statistical threshold in this cone.

The plan was committed as `f11fe77` before reading target light curves. The frozen `periods2` v2 search used the existing ZTF DR24 HATS Npix 4319 partition at RA 4.696110°, Dec −5.844200°, radius 0.08°.

The cone contained 224 r-band and 40 g-band light curves. Nine r-band sources met the declared cuts and were searched; none crossed the patch threshold (`log10 FAP < −11.1463`). There were no flags, candidates, novelty checks, or independent validation requests. The registry now contains 394 patches and 53,409 eligible light-curve searches. It does not store a unique count of all searched sources.

The partition was reused locally without downloading data. Its relative path, size, and SHA-256 are in `evidence/input-manifest.json`. The selection was based on the median past eligible-search yield followed by availability on a fixed geometry grid. It is selection-biased and cannot estimate sky-wide variability rates.
