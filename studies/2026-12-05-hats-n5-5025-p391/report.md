# Exploratory HATS patch p391

**Outcome:** no objects crossed the predeclared statistical threshold in this cone.

The plan was committed as `5ea4cbf` before reading target data. The frozen `periods2` v2 pipeline queried the already-cached ZTF DR24 HATS Npix 5025 partition at RA 344.900000°, Dec +16.150000°, radius 0.08°.

There were 224 r-band and 44 g-band light curves in the cone. Twenty-two r-band sources met all declared cuts and were searched; none crossed the patch threshold (`log10 FAP < −11.5234`). There were no flags, candidates, novelty checks, or validation requests. The registry total is now 391 patches and 53,335 eligible searches, not unique sources.

The HATS partition was reused locally with no download. Its relative path and SHA-256 are recorded in `evidence/input-manifest.json`. The target center was selected by an efficiency-oriented rule using historical per-patch eligible counts and geometric availability; this is an exploratory, selection-biased screen.

Reproduce with the existing cache:

```bash
ULTRA_HATS_DIR=/path/to/existing/ztf_dr24 systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-05-hats-n5-5025-p391/reproduce.py
```
