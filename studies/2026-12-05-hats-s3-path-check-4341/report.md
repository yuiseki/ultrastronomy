# HATS partition path check: Norder 5 / Npix 4341

The initial p501 plan committed a key based on the local collection-relative layout (`lc/dataset/...`). One anonymous S3 `HeadObject` request returned 404, and transferred no data. This establishes only that the attempted key was wrong or unavailable; it is not a HATS non-detection or a statement about the target cone.

An already-local `lc/partition_info.csv` row lists Norder 5 / Npix 4341 with 266,765 rows. The official [IRSA cloud access page](https://irsa.ipac.caltech.edu/cloud_access/index.html) gives the DR24 Lightcurves HATS prefix as `ztf/enhanced/dr24/lc/hats`, unlike the key tried here. The original plan and failed request are preserved in this archive. Any corrected-path access is a new attempt and must follow a separately committed plan with the same single-object size cap.

No light-curve values were read, no candidate was searched, and this attempt does not count as an exploration patch.
