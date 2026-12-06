# Exploratory HATS patch p676 result

The preregistered 0.03° cone at `(RA, Dec)=(70.20°, +42.26°)` in HATS NESTED pixel `[5,0,363]` contained 168 r-band and 61 g-band rows. The frozen filters yielded 38 eligible r-band light curves. The threshold was `log10(FAP) < −12.239034` for sequential index `k=675` and `n=38`. Three periodograms crossed it.

Two passed the existing local alias, neighbour and clean-g periodicity checks:

| ZTF DR24 source | r period (d) | r log10(FAP) | g period (d) | g log10(FAP) | Local result |
|---|---:|---:|---:|---:|---|
| `ZTFDR-702211200001986` | 0.417198 | −46.873 | 0.417200 | −12.290 | unresolved lead |
| `ZTFDR-702211200002993` | 1.584585 | −15.874 | 1.584512 | −3.605 | unresolved lead |

`ZTFDR-702211200002935` (r 0.249153 d, log10(FAP) −16.578) was rejected by the pre-existing alias/schedule and g-band period-mismatch checks (g 0.199452 d, log10(FAP) −1.975). The shared feature near 0.2 d does not establish a variable at either surviving source.

The two leads have only ZTF evidence. Their scientific support remains `unresolved`; novelty is `insufficiently_checked`; external registration is `not_submitted`. The run used `ULTRA_OFFLINE=1`, so no external catalogue, Pan-STARRS, ATLAS or independent time-series query was made. No ATLAS job was queued. The canonical registry now contains 675 completed patches and 61,211 eligible searches; its distinct-source count is not available. The run took 228.26 s inside the required 8 GiB / 400% CPU scope.

The plan and fixed script were committed before opening the time series as `c806870`. Compact computed outputs are in `evidence/discovery-summary.json`, `evidence/checkpoint.json`, and `candidates.json`; no raw light curves were retained. The adaptive geometry-selected cone is not a random sample. `periods2` FAP values remain model outputs and are not empirically calibrated for the correlated HATS time series. These are candidate leads, not unknown discoveries.
