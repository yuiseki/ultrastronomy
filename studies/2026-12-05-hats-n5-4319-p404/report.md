# Exploratory HATS patch p404

**Outcome:** no object passed the pre-registered search threshold; no candidate was produced.

Plan `27d07b4` was committed before reading the p404 target light curves. The frozen `periods2` v2 search used the existing ZTF DR24 HATS Npix 4319 partition at RA 6.046110°, Dec −6.694200°, radius 0.08°. The input manifest records the partition-relative path, size and SHA-256; no data were downloaded.

The cone contained 288 r-band and 40 g-band light curves. Fourteen r-band objects met the declared `catflags == 0`, epoch, date and magnitude cuts. None crossed the sequential threshold `log10 FAP < -11.359964`; consequently no local triage, catalogue request or independent validation was applicable.

The patch took 6.11 s (2.29 eligible searches/s), with zero flags, zero candidates with completed novelty checks, zero independently supported objects and zero externally confirmed objects. This small, yield-conditioned patch is consistent with the observed throughput of nearby 0.08° and 0.16° patches; it does not estimate an all-sky rate or change the search algorithm. This negative result is retained as a separate record.
