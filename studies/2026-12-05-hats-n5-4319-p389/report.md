# Exploratory HATS patch p389

**Outcome:** no objects crossed the predeclared threshold. This is not a finding that Npix 4319 lacks variable stars.

The plan was committed as `620a0ed` before querying the target cone. The search used the existing ZTF DR24 HATS partition `[5, 0, 4319]`, center RA 4.550000°, Dec −6.150000°, radius 0.08°, and the frozen `periods2` v2 pipeline.

The cone contained 324 r-band and 46 g-band light curves. Twenty-two r-band sources met the declared eligibility criteria and were tested. None crossed the sequential threshold (`log10 FAP < −11.5234`), so there were no flags, candidates, novelty checks, or validation requests. The cumulative registry now records 389 patches and 53,304 eligible searches; this is not a unique-source census.

The existing partition was 167,712,446 bytes with SHA-256 `631da615f0742198b71b6651817c2919f7b2f6b574992e2c1dd861c65b4c3192`. Its dataset-relative path and hash are preserved in `evidence/input-manifest.json`; no machine-specific absolute path or raw light curve is stored. The run took 8.6 seconds. The cone was selected from the finite local cache by prior patch counts and geometric availability, so this result is exploratory and selection-biased.

Reproduce with the existing HATS store configured:

```bash
ULTRA_HATS_DIR=/path/to/existing/ztf_dr24 systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-05-hats-n5-4319-p389/reproduce.py
```
