# Patch p018 result: ZTF DR24 HATS Npix 363

## Scope and method

This search covered the committed cone centered at `(RA, Dec) = (70.500°, +42.300°)` with radius `0.15°` in partition `[5, 0, 363]`. The partition's published MD5 matched (`81c541a516695cc91ff1504ea0b2ee95`). The selection contained 663 eligible r-band objects, from 3,500 r-band and 1,114 g-band cone rows.

The sequential patch-18 threshold was `log10(FAP) < -10.355539634460909`. All 663 periods were computed in 1,766.4 seconds; full triage and external checks completed in 2,310.5 seconds.

## Outcome

Eight objects crossed the threshold. Seven matched existing variability records and were rejected as previously catalogued; one additional object (`ZTFDR-702211100030389`) lacked a matching g-band period and was rejected at local validation. No object survived as unresolved, and this patch contributes no new-object claim.

The detailed per-object records and external query evidence are in `evidence/discovery-summary.json`. `candidates.json` passes the repository validator.

## Reproduction note

The reproduction script's copied patch identifier was corrected to p018 and committed before the light-curve analysis. The candidate-state reason mapping was also brought into line with the candidate schema before analysis, so local g-band validation failures are recorded as `insufficient_data`.
