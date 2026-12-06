# HATS exploration patch p651

## Result

The frozen `periods2` v2 extraction loaded 1,009 clean g-band series but zero r-band series with at least 20 clean epochs in the preregistered 0.08° cone. Consequently, zero r-band light curves met the search criteria and no period tests were run. Cumulative eligible searches remain 58,639 across 651 recorded patches.

The post-hoc positional histogram used to choose this cone counted 719 `filterid=2` rows in the 0.1° bin containing the cone center, but the frozen extraction found no r-band object with 20 clean measurements there. The reason for this drop is not yet resolved; possible causes include quality flags or insufficient usable epochs. The histogram count is not a count of valid light curves. This discrepancy motivates a separately planned, bounded quality-coverage diagnostic before any further cone search in this partition.

The partition input and checksum are recorded in p650's `evidence/input-manifest.json`. External catalogue requests were disabled. No candidate, novelty claim, independent validation, or discovery is reported. This post-hoc selected cone is exploratory and does not estimate the sky-wide variable-star population.
