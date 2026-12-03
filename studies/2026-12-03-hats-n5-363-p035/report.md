# Patch p035 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.500°, +43.600°)` with radius `0.08°`. The local partition supplied 1,736 r-band and 589 g-band records; 355 r-band objects met `catflags == 0` and the patch magnitude selection. All 355 were searched with the frozen `periods2` procedure in 625.0 seconds. The sequential patch threshold was `log10(FAP) < -10.650598898172657`; the cumulative searched count is 18,263.

## Outcome

No object crossed the sequential threshold. The patch produced no unresolved candidates and required no novelty or independent-survey checks.

Machine-readable results are in `evidence/discovery-summary.json`; `candidates.json` is empty.
