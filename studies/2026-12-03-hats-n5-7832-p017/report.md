# Patch p017 result: ZTF DR24 HATS Npix 7832

## Scope and method

This search covered the committed cone centered at `(RA, Dec) = (239.500°, -2.000°)` with radius `0.25°` in partition `[5, 0, 7832]`. Its published partition MD5 matched (`8041fcd18308eaf477d7791b67c556a7`). The selection contained 242 eligible r-band objects, from 1,794 r-band and 442 g-band cone rows.

The sequential patch-17 threshold was `log10(FAP) < -9.86953679246201`. The search completed 242/242 objects in 116.32 seconds.

## Outcome

One object, `ZTFDR-430212400002625`, crossed the threshold (`P = 4.804392 d`, `log10(FAP) = -20.078`). It did not have a matching g-band period, so it was rejected at the pre-registered local validation stage. External novelty checks were therefore not run, and this object is not a new-object claim.

This patch contributes zero unresolved objects. The candidate record uses `insufficient_data` to describe the absent cross-band validation; the detailed result is in `evidence/discovery-summary.json`.

## Reproduction note

The committed reproduction script initially carried the previous patch identifier. This was corrected and committed before the p017 search, with the cone and partition already matching the p017 plan. The candidate reason mapping was also corrected after validation caught that the internal triage label was not a permitted candidate-state reason. No light-curve search was repeated for that schema-only correction.
