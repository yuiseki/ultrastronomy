# Patch p037 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (70.700°, +42.900°)` with radius `0.08°`. The local partition supplied 1,753 r-band and 479 g-band records; 318 r-band objects met `catflags == 0` and the patch magnitude selection. All 318 were searched with the frozen `periods2` procedure in 811.4 seconds. The sequential patch threshold was `log10(FAP) < -10.650412440668237`; the cumulative searched count is 18,973.

## Outcome

Four objects crossed the threshold; none survived local triage. Two had exact live VSX positional matches and two had g-band period mismatches. No unresolved candidate remains from this patch.

Machine-readable results are in `evidence/discovery-summary.json`; candidate state records are in `candidates.json`.
