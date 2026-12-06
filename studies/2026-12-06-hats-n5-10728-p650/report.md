# HATS exploration patch p650

## Result

The preregistered `periods2` v2 run opened the MD5-verified ZTF DR24 HATS partition `[5, 10000, 10728]` and extracted zero r-band and zero g-band objects in the 0.08° cone centered at RA 239°, Dec −32°. Therefore, zero light curves met the planned selection and no periodicity test was performed. The sequential threshold expression for patch index 650 is recorded in the committed plan, but is not an empirical search result because `n=0`. Cumulative eligible searches remain 58,639.

A post-hoc, bounded query of the same partition confirmed that the planned cone's bounding box contains no HATS object rows. Twenty sampled rows elsewhere in the partition map to Npix 10728, so the partition itself is not empty. The coordinates in that small sample do not describe the full footprint. The defensible result is that this planned cone has no catalogue rows in this partition; it does not establish absence of astrophysical sources. See `evidence/coverage-diagnostic.json`.

The initial p650 proposal for Npix 6087 was stopped before data transfer because its corrected exact-object size was 1,556,818,714 bytes, above the preregistered 256 MiB cap. No time-series data from that proposal were read. The p650 plan that actually ran was separately committed for Npix 10728.

No candidate, novelty claim, independent validation, or discovery is reported. The input partition was downloaded once from the public ZTF DR24 HATS object store; its release MD5, local SHA-256 and byte size are in `evidence/input-manifest.json`. Raw data remain outside the repository.
