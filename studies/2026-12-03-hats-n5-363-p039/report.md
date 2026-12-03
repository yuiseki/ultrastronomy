# Patch p039 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (70.500°, +43.800°)` with radius `0.08°`. The local partition supplied 2,014 r-band and 607 g-band records; 387 r-band objects met `catflags == 0` and the patch magnitude selection. All 387 were searched with the frozen `periods2` procedure in 924.1 seconds. The sequential patch threshold was `log10(FAP) < -10.780835563373373`; the cumulative searched count is 19,876.

## Outcome

One object crossed the threshold, `ZTFDR-702215100014572` (`P_r = 1.928402 d`, `log10(FAP_r) = -15.632`). It matched a live VSX entry at the candidate position and was rejected as previously catalogued. No unresolved candidate remains from this patch.

Machine-readable results are in `evidence/discovery-summary.json`; candidate state records are in `candidates.json`.
