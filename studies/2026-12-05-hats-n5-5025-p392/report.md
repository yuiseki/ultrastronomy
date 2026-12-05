# Exploratory HATS patch p392

**Outcome:** no objects crossed the predeclared statistical threshold in this cone.

The plan was committed as `49214e2` before the p392 search. The frozen `periods2` v2 pipeline queried the existing ZTF DR24 HATS Npix 5025 partition at RA 344.960170°, Dec +17.645080°, radius 0.08°.

The cone contained 264 r-band and 62 g-band light curves. Twenty-nine r-band sources met the declared cuts and were searched. None crossed the patch threshold (`log10 FAP < −11.6501`). There were no flags, candidates, novelty checks, or independent validation requests. The registry now contains 392 patches and 53,364 eligible light-curve searches; it does not store a unique count of every searched source.

The HATS partition was reused locally without a download. Its dataset-relative path, size, and SHA-256 are recorded in `evidence/input-manifest.json`. Reproduction is available in `reproduce.py` using the same cache. The selection rule ranked partitions by median past eligible-search yield, then searched geometry-only grid locations in ranked order. This location was the first clear cone after Npix 363, 7831, and 7605 had no clear grid locations. The policy conditions on past exploration and is strongly selection-biased; this result cannot be generalized to the sky or variable-star population.

A launch attempt initially invoked the p391 script because the shell did not provide a `python` command. That partial p391 rerun was interrupted during its period scan; no p391 record was changed. The p392 run then used the corrected script and completed. The p392 plan already existed before either execution, and the completed p392 result is from the p392 center recorded above.
