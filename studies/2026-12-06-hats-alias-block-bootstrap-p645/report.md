# p645 HATS block-bootstrap FAP and alias pilot

- **Status:** completed exploratory methods pilot; no candidate promotion and no change to `periods2`.
- **Analysis date:** 2026-12-06.
- **Locked plan:** [`plan.md`](plan.md), committed as `04c5d06` before the p645 HATS search.
- **Data:** the locally held ZTF DR24 HATS partition `[5, 0, 1902]`, restricted to the p645 cone and its locked clean-r selection. Eight sources were selected by the preregistered object-id SHA-256 rule. The exact HATS object ids and selection hashes are in [`evidence/results.json`](evidence/results.json). No external request or download was made.
- **Reproduction:** `uv run python studies/2026-12-06-hats-alias-block-bootstrap-p645/reproduce.py`, with the recorded p645 partition configured explicitly; run under an 8 GiB memory limit, no swap, and 400% CPU quota. Runtime was about two minutes. Python 3.12.2. Runner SHA-256 `d6f8e33014042756aa1b399210247ecff17547528cae05b9e09c2e13d9bdae35`; `periods2.py` SHA-256 `0f3de986051706c13ec9a0bcaff6be9538df9a8397710488d69a8a167203745d`; result SHA-256 `4e7df2b8e154c92f72ffb0c6ea3a3664a2a087e4c986d6b99be9c73a6734e50e`.

## Results

The fixed-seed nightly-block procedure generated 100 null realizations for each of eight light curves (800 total) and 10 injections in each of six period/amplitude cells per source (480 total). Across the 800 null realizations, nominal `periods2` FAP values were at or below:

| Nominal FAP | Count / 800 | Fraction | Per-source 95% Wilson interval envelope |
|---|---:|---:|---:|
| 0.05 | 634 | 79.25% | 54.2%–97.2% |
| 0.01 | 366 | 45.75% | 25.5%–70.0% |
| 0.001 | 98 | 12.25% | 3.4%–26.7% |

Per-source counts are preserved in the JSON. The interval envelope is the minimum lower and maximum upper bound among eight separate 100-realization Wilson intervals. It is not a pooled confidence interval and does not account for dependence among simulated realizations from the same source.

Strongest-period recovery (allowing the locked 1% tolerance and half/double harmonics) and capture by the strongest peak within 2% of 0.199562 d were:

| Injected period | Peak-to-peak amplitude | Recovered | 0.199562 d strongest-peak capture |
|---:|---:|---:|---:|
| 0.4 d | 2× median error | 80/80 | 0/80 |
| 0.4 d | 4× median error | 80/80 | 0/80 |
| 0.75 d | 2× median error | 80/80 | 0/80 |
| 0.75 d | 4× median error | 80/80 | 0/80 |
| 2.0 d | 2× median error | 77/80 | 0/80 |
| 2.0 d | 4× median error | 80/80 | 0/80 |

Overall, 477/480 injections were recovered at the strongest peak and zero strongest peaks landed in the 0.199562 d window. These small injections do not measure sensitivity across the survey population, and a strongest-peak count does not inspect the complete periodogram for subdominant aliases.

## Interpretation and limits

The block-bootstrap realizations produced substantially more small nominal FAPs than their labels suggest. This is a warning that the white-noise FAP can be badly optimistic under this resampling model, not a calibrated estimate of the real false-positive rate. The eight objects were selected without period-search outcomes, but they were not independently established constant stars. Residuals may retain real low-amplitude or nonstationary astrophysical variability; resampling whole observing-night blocks can also preserve within-night structure and interact with the cadence window. These explanations are not distinguished here. The pilot used one convenient patch, only 100 null replicates per source, and does not validate extreme FAP tails or the family-wise sequential threshold under real survey systematics.

The injection experiment did not support the specific hypothesis that the 0.199562 d alias supplants these three injected periods under this model: nearly all injected signals were the strongest recovered peak, and none was replaced by that alias. It does not rule out alias-driven misses for other periods, amplitudes, source brightnesses, cadence patterns, or common-mode systematics. The prior p020 pilot's white-noise result is preserved; this analysis neither replaces it nor changes the search algorithm.

### Execution deviations and preserved invalid output

The default HATS path initially failed before light curves were processed; the recorded p645 partition location was then supplied explicitly. The first correctly configured, per-series run was stopped after approximately 14 minutes before completing a source or writing results. A batched implementation was committed to reuse the same frequency work across simulated series. Its first completed output had an injection aggregation defect and is preserved as [`evidence/invalid-batched-results.json`](evidence/invalid-batched-results.json); no injection values from it are used. The reducer was corrected and committed before the final run. The locked data selection, seed, simulation count/order, thresholds, signal amplitudes, and per-series `periods2` search were unchanged. Details are in [`execution-notes.md`](execution-notes.md); relevant commits are `0679559` and `c20f3df`.

## Next discriminating work

Do not change the production search based on this pilot. A follow-up should first use prespecified, independently checked quiet sources or a model that removes coherent variability without consulting the tested FAP outcome. Compare white-noise, nightly-block, and source-common-mode nulls on the exact cadence and quoted errors; inspect the full strongest and secondary peaks in the alias neighborhood; stratify injections by observed cadence and error; and retain a held-back patch for a separate check. The 0.199562 d hypothesis remains open outside this one sample.
