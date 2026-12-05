# Exploratory HATS patch p402: larger-cone comparison

**Outcome:** one statistical flag; it was a previously catalogued variable and was rejected for novelty. No new candidate survived.

The plan was committed as `2db3959` before reading target light curves. The unchanged frozen `periods2` v2 pipeline searched the existing ZTF DR24 HATS Npix 4463 partition at RA 28.700000°, Dec +4.078030°, radius 0.16°.

The cone contained 1,159 r-band and 204 g-band light curves. Fifty-three r-band sources passed the declared cuts. One had `P_r=1.168660 d`, `log10 FAP=-25.417`, with a matching g-band period `1.168675 d`; it passed the cumulative threshold. The 15-arcsecond live VSX query matched Gaia DR3 2512723956000535040 at 0.034 arcseconds (VSX OID 2759497, RS type). The pipeline correctly recorded `rejected` with reason `catalogued:VSX_live_15`. SIMBAD and the VizieR all-catalogue inventory were short-circuited after that VSX hit. Pan-STARRS mean-catalogue photometry was queried, but no independent time-series validation was performed. No ATLAS request or human submission was made.

The registry now contains 402 patches and 53,593 eligible light-curve searches (not unique sources). The local partition was reused without download; its relative path, size, and SHA-256 are in the input manifest. Runtime was 254.25 s, or 0.21 eligible searches/s. This was far slower than the descriptive p393–p399 0.08° baseline (97/40.96 = 2.37/s) and p400–p401 0.16° result (79/33.03 = 2.39/s). The larger-cone comparison is selected and small; the single known-variable flag does not establish improved discovery performance.
