# Exploratory discovery result: HATS patch p671

The preregistered 0.34° cone centered at RA 177.84°, Dec +11.00° in local HATS NESTED pixel `[5,0,6951]` contained 3,150 r-band and 349 g-band catalogue rows. The frozen selection yielded 172 eligible r-band curves. Three crossed the sequential threshold `log10(FAP) < −12.888326` (k=670, n=172); all three were rejected by the preregistered local triage:

| ZTF DR24 object | r period (d) | r log10(FAP) | g period (d) | Triage outcome |
|---|---:|---:|---:|---|
| `ZTFDR-524207200003650` | 0.496499 | −70.489 | 0.496495 | Alias/schedule flag |
| `ZTFDR-524207200004493` | 0.989458 | −16.103 | 94.061539 | Alias/schedule flag and g-band mismatch |
| `ZTFDR-524207200004426` | 0.199562 | −14.068 | 0.249124 | Alias/schedule flag and g-band mismatch |

The 0.199562 d signal is close to a 0.2 d (five-per-day) schedule harmonic and was caught by the existing alias screen. This is consistent with the concern that strong schedule structure can dominate the periodogram, but it does not establish that an underlying astrophysical period was hidden. No algorithm was changed, and no external catalogue, PS1, or independent-survey requests were made (`ULTRA_OFFLINE=1`). No candidate remains from this patch.

The registry now records 60,397 eligible searches over 670 completed patches. Runtime was 81.0 s inside the 8 GiB / 400% CPU scope. The plan and fixed script were committed as `c2b2714` before the HATS time-series read. This is an adaptive, geometry-selected cone within an already-used partition and cannot estimate sky-wide yield. HATS FAP calibration remains unresolved; this local triage is not a calibration study. Raw HATS data and the large execution checkpoint are not stored in Git.

Reproduction uses the committed `reproduce.py` against the existing local partition with `ULTRA_OFFLINE=1` and the resource scope in `AGENTS.md`. The compact computed results and all three rejected states are recorded in `evidence/discovery-summary.json` and `candidates.json`.
