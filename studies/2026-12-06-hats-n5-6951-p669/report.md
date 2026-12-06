# Exploratory discovery result: HATS patch p669

The preregistered 0.16° cone centered at RA 177.95°, Dec +10.47° in local HATS NESTED pixel `[5,0,6951]` contained 805 r-band and 114 g-band catalogue rows. The frozen selection yielded 58 eligible r-band curves. At the sequential threshold `log10(FAP) < −12.4` (k=668, n=58), zero curves were flagged. No local candidate triage or external-catalogue request was needed (`ULTRA_OFFLINE=1`).

The registry now records 59,891 eligible searches over 668 completed patches; p665 was not a trial because it read no time-series rows, and p668 added no eligible curves. Runtime was 36.7 s inside the 8 GiB / 400% CPU scope.

This was an adaptive exploratory search: its 0.16° radius was selected after nearby p666 and p667 results were known, using a different non-overlapping region in the same available partition. The small local search history cannot estimate all-sky yield. The null result only describes this sampled cone. Plan and fixed script commit `6ce62a6` preceded the HATS read; the algorithm and thresholds were unchanged. No raw HATS data are stored in Git.
