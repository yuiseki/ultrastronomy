# Exploratory HATS patch p677 result

The preregistered 0.03° cone at `(RA, Dec)=(70.68°, +42.12°)` in HATS NESTED pixel `[5,0,363]` contained 168 r-band and 74 g-band rows. The frozen quality filter yielded 49 eligible r-band curves. At sequential index `k=676`, the locked threshold was `log10(FAP) < -12.350731`. Two periodograms crossed the threshold; neither survived the existing local triage.

| ZTF DR24 source | r period (d) | r log10(FAP) | g period (d) | g log10(FAP) | Rejection |
|---|---:|---:|---:|---:|---|
| `ZTFDR-702211100043567` | 0.510625 | −69.523 | 0.510620 | −45.427 | `alias_or_schedule` |
| `ZTFDR-702211100038887` | 0.792716 | −14.336 | 0.826047 | −0.622 | `neighbour_or_blend`; `g_band_missing_or_period_mismatch` |

Thus p677 produced no surviving candidate and no external or ATLAS request was made. The two p676 candidates were also deprioritized in separate identity screens after sub-0.1″ prior VSX type-E matches; one additionally has Gaia DR3 `phot_variable_flag=VARIABLE`. Those catalog classifications do not recover the p676 periods, so scientific support remains unresolved, and the full VizieR novelty inventory is still incomplete.

The canonical registry now records 676 completed patches and 61,260 eligible searches. Runtime was 225.97 seconds in the required 8 GiB / zero-swap / 400% CPU scope. This geometry-selected exploratory patch is not a random sample. Its very small model FAP values are not empirical calibration evidence for correlated HATS data. The fixed script and plan were committed before opening the data; compact outputs are in `evidence/discovery-summary.json`, `evidence/checkpoint.json`, and `candidates.json`. Raw time series were not retained.
