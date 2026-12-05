# Execution deviation record

The first execution on 2026-12-05 read the two predeclared local partitions and selected the fixed primary and controls, then stopped before any null or injection periodogram completed. `periods2.best_periods` expects a sequence of time series in rows and transposes that input internally. The runner passed arrays in time-by-realization orientation, causing a dimension mismatch at the first null call.

This is an implementation defect, not an analysis-plan change. The runner now passes the same simulated values transposed into the API's documented row-per-series orientation. The fixed partition paths, sample, selection, random seed, number of simulations, signal grid, unchanged `periods2` implementation, and interpretation limits remain as committed in `plan.md`. No simulation results existed from the failed run. Since the real input partitions were read before the defect was reached, the rerun remains retrospective exploratory work and is not confirmatory. The failure log is retained outside Git at `.git/hats-fap-alias-pilot.log` and the corrected result will report both this deviation and the runner hash.

If the corrected run fails against the frozen plan or exact input data, stop and preserve the failure rather than changing the analysis plan or substituting sources.

After the successful run, CI found that the supplemental diagnostic's reproduction script contained a machine-specific absolute path. The script was changed to resolve partitions through the repository's `data_paths.hats_partition` helper. This portability-only edit happened after measurement; the executed script hash in the manifest remains the historical hash, and no data or result was recomputed.
