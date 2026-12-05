## Second path check (separate request)

A second anonymous `HeadObject` request, now using the official `lc/hats` prefix and `us-east-1`, also returned 404. It still transferred no data. Review of the [IRSA ZTF DR24 HATS tutorial](https://caltech-ipac.github.io/irsa-tutorials/ztf-lightcurves/) shows that the collection path also contains the catalog directory `ztf_dr24_lc-hats` before `dataset/`. That exact official object key has not yet been requested. No light-curve data were read, and the two 404s are path failures, not evidence that the region lacks sources.
