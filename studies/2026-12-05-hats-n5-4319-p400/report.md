# Exploratory HATS patch p400: larger-cone comparison

**Outcome:** no objects crossed the predeclared statistical threshold in this cone.

The larger-cone plan was committed as `1351d39` before reading target light curves. The unchanged `periods2` v2 pipeline queried cached ZTF DR24 HATS Npix 4319 at RA 5.346110°, Dec −6.694200°, radius 0.16°.

The cone contained 1,105 r-band and 231 g-band light curves. Thirty-four r-band sources passed the predeclared cuts and were searched; none crossed `log10 FAP < −11.7367`. No flags, candidates, novelty checks or independent validation requests resulted. The registry now contains 400 patches and 53,495 eligible light-curve searches; it does not store a unique count.

The partition was reused locally without download; the input manifest records relative path, size and SHA-256. The post-outcome exploratory comparison used p393–p399 (seven 0.08° patches: 97 eligible sources in 40.96 s, 2.37 eligible/s) as a local baseline. P400 yielded 34 eligible sources in 13.45 s, 2.53 eligible/s (about 1.07×), while eligible sources per patch rose from 13.9 to 34 (2.45×). Neither selection produced a flag. These wall-time ratios are descriptive only: the samples are tiny, yield-conditioned and not an untouched confirmation set. They do not establish improved scientific detection performance.
