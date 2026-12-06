# HATS exploratory search p657

## Result

Patch `hats-n5-10239-p657` searched 32 eligible HATS r-band light curves and produced no sequential-threshold flags, rejected candidates, or unresolved survivors. This is a negative result for this sampled cone; it does not constrain the wider variable-star population.

## Frozen plan and scope

The plan was committed before reading the local HATS time series. The cone is centered at RA 135.0°, Dec −1.2°, radius 0.08°, in partition `[5, 10000, 10239]`. It fills a spatial gap adjacent to earlier cones in this same partition, so the selection is spatially targeted and is not an independent random sample. The search retained the existing `periods2` procedure, `filterid=2`, `catflags == 0`, magnitude range r=[15.5, 18.2], and the existing minimum-epoch and sequential correction rules.

## Data and execution

The existing local HATS Parquet data were read from the explicitly configured `ULTRA_HATS_DIR`; no download or external catalogue request was made. The cone contained 364 r-band and 60 g-band rows before quality and epoch selection. Of these, 32 r-band light curves were eligible for period searches. The patch threshold was `log10(FAP) < -12.14094`; the cumulative threshold remained `-10.0` after 59,043 eligible searches. The run completed in 16.32 seconds with exit code 0.

## Interpretation and reproducibility

No candidate-level scientific or novelty claim follows from this patch. The exact frozen plan, executable script, machine-readable summary, and empty candidate list are preserved alongside this report. The registry and exploration ledger record the same totals. The result is exploratory and was not used to alter the period algorithm.
