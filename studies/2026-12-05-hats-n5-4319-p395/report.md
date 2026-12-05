# Exploratory HATS patch p395

**Outcome:** no objects crossed the predeclared statistical threshold in this cone.

The plan was committed as `ddae9f3` before reading target light curves. The frozen `periods2` v2 search used the existing ZTF DR24 HATS Npix 4319 partition at RA 4.946110°, Dec −6.494200°, radius 0.08°.

The cone contained 240 r-band and 42 g-band light curves. Ten r-band sources met the declared cuts and were searched; none crossed the patch threshold (`log10 FAP < −11.1943`). There were no flags, candidates, novelty checks, or independent validation requests. The registry now contains 395 patches and 53,419 eligible light-curve searches, not unique sources.

The partition was reused locally without downloading data. Its relative path, size and SHA-256 are recorded in `evidence/input-manifest.json`. Selection used median past eligible-search yield followed by fixed-grid geometry, so this screen is selection-biased and cannot estimate all-sky rates.
