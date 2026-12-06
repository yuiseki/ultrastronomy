# HATS exploratory search p663

## Result

The planned 0.04° cone in NESTED HATS partition `[5,0,363]` contained 426 r-band and 204 g-band catalogue rows. Applying the preregistered filters left 107 eligible r-band curves. `periods2` flagged one at the sequential threshold `log10 FAP < -12.673066` (patch index 663, 107 tests); the cumulative eligible-search count is 59,763 and the descriptive cumulative Bonferroni threshold remains −10.0. Runtime was 394.8 s, exit code 0, under the 8 GiB memory / 400% CPU scope, using the explicit local HATS directory in offline mode.

The survivor is `ZTFDR-702215300007420` (RA 69.8189545°, Dec +43.1639099°): r=15.9733, 897 clean r-band points, P=4.430529 d and `log10 FAP = −20.767`. Its local g-band counterpart has 498 clean points, P=4.430535 d, g=16.8531 and `log10 FAP = −7.029`; the period match passed existing local triage, with no alias/schedule or brighter-neighbour rejection recorded. This is same-survey corroboration, not independent validation. The candidate remains scientifically `unresolved`; novelty is `insufficiently_checked`, and no external registration or ATLAS job exists.

## Scope

This was a targeted geometry-only gap selection in Npix 363, not a random sample. The 4.43 d period is within the frozen search's 0.1–100 d range and was not produced by a changed algorithm. Its small formal FAP is based on the white-noise model and must not be read as a calibrated real-data probability. One survivor is a research lead, not a discovery claim.

## Reproduction

Plan and frozen script were committed as `356255f` before reading the target time series. `evidence/discovery-summary.json` and `evidence/checkpoint.json` record counts, thresholds and completion. `uv run ultra candidates studies/2026-12-06-hats-n5-363-p663/candidates.json` returned `ok`. Raw HATS data are not stored in the repository.
