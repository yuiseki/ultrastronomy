# Exploratory HATS patch p405

**Outcome:** no object passed the pre-registered search threshold; no candidate was produced.

Plan `3688177` was committed before reading p405 target light curves. The frozen `periods2` v2 search used the existing ZTF DR24 HATS Npix 4319 partition at RA 5.896110°, Dec −6.444200°, radius 0.08°. The input manifest records the partition-relative path, size and SHA-256; no data were downloaded.

The cone contained 222 r-band and 49 g-band light curves. Fifteen r-band objects met the declared `catflags == 0`, epoch, date and magnitude cuts. None crossed the sequential threshold `log10 FAP < -11.392072`; therefore no local triage, catalogue request or independent validation was applicable.

The patch took 6.47 s (2.32 eligible searches/s), with zero flags, zero candidates with completed novelty checks, zero independently supported objects and zero externally confirmed objects. Together, p404 and p405 searched 29 eligible objects in 12.58 s with no flags. These are small, yield-conditioned exploratory samples, not estimates of an all-sky rate. The negative result is retained as a separate record.
