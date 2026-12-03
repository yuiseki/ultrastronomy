# Patch p036 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (70.300°, +42.600°)` with radius `0.08°`. The local partition supplied 1,658 r-band and 611 g-band records; 392 r-band objects met `catflags == 0` and the patch magnitude selection. All 392 were searched with the frozen `periods2` procedure in 690.0 seconds. The sequential patch threshold was `log10(FAP) < -10.71779029185474`; the cumulative searched count is 18,655.

## Outcome

Four objects crossed the threshold; none survived local triage. One exactly matched a live VSX position; two had g-band period mismatches; one had alias/schedule risk and a g-band period mismatch. No unresolved candidate remains from this patch.

Machine-readable results are in `evidence/discovery-summary.json`; candidate state records are in `candidates.json`.
