# Exploratory HATS patch p678 result

The preregistered 0.03° cone at `(RA, Dec)=(71.00°, +42.66°)` in HATS NESTED pixel `[5,0,363]` contained 304 r-band and 92 g-band rows. The frozen filters yielded 50 eligible r-band curves. At sequential index `k=677`, the locked threshold was `log10(FAP) < -12.360788`; no periodogram crossed it.

No candidate survived, no external catalogue query or ATLAS request was made, and no time series were retained. The canonical registry now records 677 completed patches and 61,310 eligible searches. Runtime was 140.39 seconds within the required 8 GiB / zero-swap / 400% CPU scope. This geometry-selected patch is not a random sample and does not estimate population prevalence; the model FAP remains uncalibrated for correlated HATS time series.

The plan and fixed script were committed before the HATS read. Compact results are in `evidence/discovery-summary.json`, `evidence/checkpoint.json`, and `candidates.json`.
