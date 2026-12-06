# Exploratory HATS patch p672 result

The preregistered 0.48° cone centered at RA 157.50°, Dec +11.38° in local HATS NESTED pixel `[5,0,6896]` contained 8,521 r-band and 1,589 g-band rows. The locked clean-r selection yielded 350 eligible curves. With the unchanged `periods2` procedure and sequential threshold `log10(FAP) < −13.198160` (k=671, n=350), **zero curves were flagged**. There were no candidates for local triage, novelty screening, or independent follow-up.

The first attempt to launch p672 ended before opening the data because its wrapper pointed to a nonexistent `Npix=6951` study path. The original failure log is retained at `.git/ultra-p672.log`; the successful retry used the already-committed p672 plan and script, logged separately at `.git/ultra-p672-retry.log`. The initial invocation was not a data trial and did not change the analysis plan.

The successful analysis took 431.0 s within the required 8 GiB / 400% CPU scope and used the existing local HATS partition only (`ULTRA_OFFLINE=1`). No external requests were made. The registry now records 60,747 eligible light-curve searches over 671 completed patches. Unique-source counts are not stored, and this adaptive geometry-selected cone is not representative of the sky. This negative result neither calibrates the FAP nor constrains the wider variable-star population. No discovery or candidate claim follows from this patch.

Reproduction uses the committed `reproduce.py` with the pre-existing local partition, `ULTRA_OFFLINE=1`, and the resource limits in `AGENTS.md`. The fixed plan and script were committed before the time-series read as `f76a43c`. Compact results are recorded in `evidence/discovery-summary.json`; raw HATS data are not stored in Git.
