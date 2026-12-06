# Execution notes

The first reproduction attempt used the default HATS location and failed while
opening the configured Parquet partition; no study light curves were processed
by that attempt. The partition used by the p645 run was then supplied explicitly
from its recorded data directory.

The first correctly configured computation was stopped after approximately 14
minutes while processing the preregistered simulations. It had not finished a
source and had not written result records. It repeatedly recomputed the same
period grid for each simulation, making the pilot unnecessarily slow. Before
restarting, the runner was changed to pass the same simulated series together
to `periods2.best_periods`, which shares frequency-grid and trigonometric work
for series with identical observation times. The number and order of null and
injection simulations, fixed seed, data, thresholds, and per-series frozen
period-search/FAP calculation are unchanged. This is an execution optimization,
not a change to the scientific plan. The completed result will record this
deviation and the aborted, non-result-producing attempt.

The first completed batched run exposed an injection aggregation defect during
output review: metadata was appended once per realization while the reducer
consumed ten realizations per row. Its output is preserved as
`evidence/invalid-batched-results.json`; its null FAP tallies are structurally
complete, but no injection result from that file is used. The metadata now has
one row per preregistered period/amplitude cell, matching the ten-result
reduction. The fixed random seed and generated simulation order are unchanged;
the corrected run writes `evidence/results.json`.
