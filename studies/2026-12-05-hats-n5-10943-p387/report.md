# Exploratory HATS patch p387

**Outcome:** negative/empty-cone result. This is not a null result about variability in the partition or sky region as a whole.

The plan was committed as `c3d1791` before reading light curves. It selected the locally cached Norder=5, Npix=10943 partition and a non-overlapping 0.08° cone centered at RA 191.543205°, Dec −32.322354°. The frozen `periods2` v2 pipeline and the predeclared quality cuts were unchanged.

The cone contained zero r-band and zero g-band light curves. Consequently, zero sources met eligibility, zero statistical trials were run, and there were no flags, candidates, rejections, or novelty/validation actions. Registry size increased from 386 to 387 completed patches; the eligible-search cumulative total remains 53,274. The threshold value recorded for an empty patch does not represent any tested p-value.

The existing local input partition was 3,711,004 bytes. Its relative path, retrieval-independent dataset identifier, and SHA-256 are recorded in `evidence/input-manifest.json`; the absolute host path is deliberately omitted. Reproduction uses the configured local HATS store:

```bash
ULTRA_HATS_DIR=/path/to/existing/ztf_dr24 systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-05-hats-n5-10943-p387/reproduce.py
```

This cone was selected using partition metadata and registry geometry, not source density. Its emptiness therefore gives no basis for concluding that Npix 10943 is sparse overall. The result is retained as an exploratory negative outcome; no algorithm or candidate state changed.
