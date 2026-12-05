# Exploratory HATS patch p390

**Outcome:** no objects crossed the predeclared threshold. This is a negative screen for this cone, not a claim that the region contains no variables.

The plan was committed as `b2d5e32` before reading the target light curves. The frozen `periods2` v2 procedure searched the existing ZTF DR24 HATS partition `[5, 0, 4463]` at RA 26.900000°, Dec +3.600000°, radius 0.08°.

The cone contained 256 r-band and 40 g-band light curves. Nine r-band sources met all eligibility cuts and were tested. None crossed the sequential threshold (`log10 FAP < −11.1375`); there were zero flags and no candidates to follow up. The registry rises to 390 patches and 53,313 eligible searches, not unique sources.

The input partition was 169,117,414 bytes, SHA-256 `da1746d9e20fb272e1b7ad917df429caae5fb43e2d8530e5a5a5e758ac5a18b8`. Its dataset-relative path and hash are in `evidence/input-manifest.json`; no raw time series or machine-specific path is committed. The run took 44.57 seconds. Selection is conditional on prior patch counts and geometric availability in the finite local cache, and cannot be generalized to the sky or variable-star population.

Reproduce with the already-present HATS store:

```bash
ULTRA_HATS_DIR=/path/to/existing/ztf_dr24 systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-05-hats-n5-4463-p390/reproduce.py
```
