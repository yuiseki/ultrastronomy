# Patch p021 result: ZTF DR24 HATS Npix 363

## Scope and method

This search used the local, MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (70.800°, +42.600°)` with radius `0.10°`. The cone contained 2,177 r-band and 525 g-band source records; 374 r-band objects met the selection.

The sequential patch-21 threshold was `log10(FAP) < -10.237513577756607`. All 374 objects were searched in 836.0 seconds.

## Outcome

Five objects crossed the threshold. One matched live VSX (`ZTFDR-702215400035440`). The other four failed local validation: three lacked a matching g-band period and two of those also had a near-alias/schedule flag. No object survived as unresolved, so this patch contributes no new-object claim.

Per-object and external evidence is in `evidence/discovery-summary.json`. `candidates.json` passes the repository validator.
