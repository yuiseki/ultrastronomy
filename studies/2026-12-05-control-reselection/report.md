# Control-selection sensitivity reanalysis

**Status:** retrospective exploratory reanalysis. It does not alter the original audit or establish a cause for high flag rates.

The original audit plan called for nearest completed `periods2` patches with the same `catflags == 0` quality selection, and an eligible denominator within a factor of two. The original implementation added a `<=10%` flag-rate filter absent from the plan, did not explicitly test the `quality_filter` metadata, and selected p006 and p009 from before sequential correction began at p014. The five selected controls happen to record the planned quality filter, but this cannot repair the undocumented selection condition or mixed-threshold era.

The separate plan for this sensitivity analysis was committed as `bed7332` before its control-selection and rate computation. It requires exact quality-filter equality, p014 or later, denominator matching, nearest distinct controls, and no observed flag-rate cap. All target patches are excluded from the control pool.

| Target | Reselected control | Separation (deg) | Control eligible | Control flagged | Rate |
|---|---|---:|---:|---:|---:|
| p020 | p120 | 1.046 | 139 | 17 | 12.23% |
| p089 | p016 | 41.774 | 544 | 9 | 1.65% |
| p090 | p178 | 0.513 | 102 | 24 | 23.53% |
| p137 | p149 | 0.291 | 276 | 86 | 31.16% |
| p166 | p126 | 0.810 | 123 | 29 | 23.58% |
| **Pooled controls** | 5 distinct patches | — | **1,184** | **165** | **13.94%** (95% Wilson: 12.08–16.03%) |

The anomaly targets remain 1,261/1,531 = 82.36% (95% Wilson: 80.38–84.19%). Four controls are nearby p7605 patches. The revised contrast is still high but substantially smaller than the original 0.68% control rate. The selected controls also show high local flag rates, consistent with spatial/field heterogeneity as one possibility. This is not a causal comparison: control choice and data are retrospective, and the design is not a same-field matched experiment.

Evidence is pinned to committed records at `f6983f5c9ecd6cd0f6ef0aa766c00a2df3af69cf`; the machine-readable summary includes registry and per-summary hashes. Reproduce with:

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-05-control-reselection/reproduce.py
```

No raw light curves were opened by this reanalysis. It cannot determine whether the local elevated rates are caused by cadence, instrument, pipeline, astrophysical population, or a combination.
