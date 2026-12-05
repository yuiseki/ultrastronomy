# Exploratory HATS patch p388

**Outcome:** no objects crossed the predeclared screening threshold. This is a patch-level exploratory result, not evidence that the field has no variable stars.

The plan was committed as `8c7e986` before reading the light curves. The selected locally cached ZTF DR24 HATS partition was Norder=5, Npix=4319; the cone center was RA 4.500000°, Dec −5.850000°, with radius 0.08°. The frozen `periods2` v2 search and the predeclared quality cuts were used without algorithm changes.

The cone contained 228 r-band and 36 g-band light curves. Eight r-band sources met the full eligibility criteria and were tested. None crossed the sequential threshold (`log10 FAP < −11.0819` for this patch), so there were zero flags, candidates, rejected flags, novelty checks, or validation actions. The registry now records 388 completed patches and 53,282 eligible searches. These patch-level counts do not identify unique sources across the entire registry.

The exact input partition was 167,712,446 bytes. Its dataset-relative path and SHA-256 are recorded in `evidence/input-manifest.json`; no machine-specific absolute path is retained. Reproduce with the existing HATS store configured:

```bash
ULTRA_HATS_DIR=/path/to/existing/ztf_dr24 systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- uv run python studies/2026-12-05-hats-n5-4319-p388/reproduce.py
```

The search took 3.08 seconds in this environment. The field was chosen through an outcome-aware selection rule using prior patch counts and geometric availability in the finite local cache. It is not a random sample and must not be generalized to the sky or variable-star population.
