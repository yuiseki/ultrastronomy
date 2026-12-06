# HATS exploratory search p662

## Result

The planned 0.06° cone in NESTED HATS partition `[5,0,363]` contained 617 r-band and 204 g-band catalogue rows. Applying the precommitted filters left 116 eligible r-band curves. `periods2` flagged two at the sequential threshold `log10 FAP < -12.706830` (patch index 662, 116 tests); the cumulative eligible-search count is 59,656 and the descriptive cumulative Bonferroni threshold remains −10.0. The run took 663.2 s and exited 0 under the 8 GiB memory / 400% CPU scope, using the explicitly configured local HATS store and offline mode.

One flag, `ZTFDR-702211100005571`, was locally rejected because the g-band period (1.157879 d) did not match the r-band period (7.194866 d). The other, `ZTFDR-702211100001981`, remains unresolved: its r-band period is 23.823994 d (`log10 FAP = −40.377`, 896 points), and the g-band period is 23.821658 d (`log10 FAP = −5.771`, 498 points), a close same-survey period match. It passed the existing local alias, schedule and brighter-neighbour checks. This same-survey agreement is not independent validation. No external catalogue or non-ZTF data were queried in the locked search; novelty is `insufficiently_checked`, no ATLAS job was sent, and the object is not counted as a new discovery.

## Selection limits

The center was selected from registry geometry alone to fill a small gap in Npix 363. This targeted field is not a random sky sample and cannot support an all-sky rate or population claim. The period and threshold implementation were not changed. The small g-band FAP is descriptive and is not a second independent trial or a recalibrated probability.

## Reproduction

The search plan and frozen script were committed as `fdf8656` before the target time series was read. Re-run with `ULTRA_HATS_DIR` set to the existing ZTF DR24 HATS store and `ULTRA_OFFLINE=1`, inside the resource-bounded scope stated in the plan. The authoritative summary and resume checkpoint are in `evidence/discovery-summary.json` and `evidence/checkpoint.json`; raw survey data are not stored in the repository. The candidate structure validator returned `ok`.
