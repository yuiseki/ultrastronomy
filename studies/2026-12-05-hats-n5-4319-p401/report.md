# Exploratory HATS patch p401: larger-cone continuation

**Outcome:** no objects crossed the predeclared statistical threshold in this cone.

The plan was committed as `0e4cc73` before reading target light curves. The unchanged frozen `periods2` v2 pipeline searched the existing ZTF DR24 HATS Npix 4319 partition at RA 6.646110°, Dec −5.944200°, radius 0.16°.

The cone contained 1,026 r-band and 197 g-band light curves. Forty-five r-band sources passed the declared cuts; none crossed `log10 FAP < −11.8606`. No flags, candidates, novelty checks, or independent validation requests resulted. The registry now contains 401 patches and 53,540 eligible light-curve searches, not unique sources.

This partition was reused locally without download; its relative path, size and SHA-256 are recorded in the input manifest. As a descriptive, post-outcome comparison, p393–p399 (seven 0.08° patches) searched 97 eligible sources in 40.96 s (2.37/s). The two 0.16° patches p400–p401 searched 79 in 33.03 s (2.39/s), or 1.01× the eligible-search throughput, while eligible sources per patch rose from 13.9 to 39.5 (2.85×). Neither group produced a flag. The runs are small, yield-conditioned, and not an untouched confirmation sample; these counts do not establish better scientific discovery performance.
