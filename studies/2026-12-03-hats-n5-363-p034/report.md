# Patch p034 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (70.300°, +43.600°)` with radius `0.08°`. The local partition supplied 1,901 r-band and 604 g-band records; 364 r-band objects met `catflags == 0` and the patch magnitude selection. All 364 were searched with the frozen `periods2` procedure in 664.6 seconds. The sequential patch threshold was `log10(FAP) < -10.636648345041587`; the cumulative searched count is 17,908.

## Outcome

No object crossed the sequential threshold. The patch produced no unresolved candidates and required no novelty or independent-survey checks.

Machine-readable results are in `evidence/discovery-summary.json`; `candidates.json` is empty.
