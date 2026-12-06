# p655 result: HATS Norder 5 Npix 10239

## Status

Exploratory search completed on 2026-12-06. The plan and frozen search script were committed before the exact-object size check, transfer, or light-curve read. The locally stored 178,721,232-byte ZTF DR24 HATS object passed release MD5 verification; provenance and SHA-256 are in [input-manifest.json](input-manifest.json). Raw data remains outside Git.

## Frozen search and result

The preregistered 0.08° cone centered at (RA, Dec) = (135.0°, −2.0°) maps to `[5,10000,10239]`. The target came from a metadata-only selection of unrepresented Norder-5 partitions at moderate Galactic latitude; it was not selected randomly and does not represent an all-sky sample. The frozen selection was r band, `catflags == 0`, HMJD < 61041, at least 100 epochs, and median magnitude 15.5–18.2. The existing `periods2` implementation and alias masks were unchanged. For 41 eligible light curves, the sequential threshold was `log10(FAP) < -12.2459`.

The local Parquet query found 462 r-band and 79 g-band sources in the cone. Forty-one r-band curves met the frozen eligibility criteria. All 41 period searches completed; zero crossed the threshold, and therefore zero candidates were flagged, rejected, or left unresolved. The registry's cumulative count increased from 58,662 to 58,703 eligible searches. This is a count of searches, not unique sources.

## Interpretation and limitations

This is a negative result for the specified cone, quality cuts, period-search implementation, and threshold. It does not establish that the region contains no variable stars. No external catalogue requests were made (`ULTRA_OFFLINE=1`); the existing CDS service incident remains the reason novelty requests are deferred. Since no candidates were flagged, novelty checks and independent validation were not applicable.

## Reproduction

From the repository root, with the `studies` dependencies installed:

```sh
ULTRA_HATS_DIR=/path/to/hats/ztf_dr24 \
ULTRA_OFFLINE=1 \
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
  uv run --extra studies python studies/2026-12-06-hats-n5-10239-p655/reproduce.py
```

Plan: [plan.md](plan.md). Data provenance: [input-manifest.json](input-manifest.json). Machine-readable output: [discovery-summary.json](evidence/discovery-summary.json).
