# Patch p032 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (70.500°, +43.400°)` with radius `0.08°`. The local partition supplied 1,542 r-band and 401 g-band records; 288 r-band objects met `catflags == 0` and the patch magnitude selection. All 288 were searched with the frozen `periods2` procedure in 579.1 seconds. The sequential patch threshold was `log10(FAP) < -10.483056405957026`; the cumulative searched count is 17,215.

## Outcome

Three objects crossed the threshold; none survived local triage. `ZTFDR-702215100034390` was rejected for alias/schedule risk and g-band mismatch; `ZTFDR-702215100024322` for g-band mismatch; and `ZTFDR-702215400027225` for a brighter-neighbour/blend risk and g-band mismatch. No novelty or independent-survey checks were needed for these rejected objects.

No unresolved candidate remains from this patch. These results make no claim about new or discovered objects.

Machine-readable results are in `evidence/discovery-summary.json`; candidate state records are in `candidates.json`.
