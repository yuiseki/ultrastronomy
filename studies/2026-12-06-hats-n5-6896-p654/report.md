# p654 result: HATS Norder 5 Npix 6896

## Status

Exploratory search completed on 2026-12-06. The HATS Parquet object was read locally with `ULTRA_HATS_DIR=/home/yuiseki/Workspaces/tmp/_datasets/ultrastronomy/hats/ztf_dr24`; its 131,147,154 bytes matched the ZTF DR24 release MD5. The input manifest records the object URL and hashes. Raw data remains outside Git.

## Frozen search and result

The preregistered 0.08° cone centered at (RA, Dec) = (157.5°, +10.0°) maps to `[5,0,6896]`. The frozen selection was r band, `catflags == 0`, HMJD < 61041, at least 100 epochs, and median magnitude 15.5–18.2. The existing `periods2` implementation and alias masks were unchanged. The per-patch sequential threshold was `log10(FAP) < -11.5349` for 8 eligible light curves.

The local Parquet query found 175 r-band and 21 g-band sources in the cone. Eight r-band curves met the frozen eligibility criteria. All eight period searches completed; zero crossed the threshold, and therefore zero candidates were flagged, rejected, or left unresolved. The registry's cumulative count increased from 58,654 to 58,662 eligible searches. This is a count of searches, not unique sources.

## Interpretation and limitations

This is a negative result for the specified cone, quality cuts, period-search implementation, and threshold. It does not establish that the region contains no variable stars. No external catalogue requests were sent during this run (`ULTRA_OFFLINE=1`); since no candidates were flagged, novelty checks and independent validation were not applicable.

## Reproduction

From the repository root, with the `studies` dependencies installed:

```sh
ULTRA_HATS_DIR=/home/yuiseki/Workspaces/tmp/_datasets/ultrastronomy/hats/ztf_dr24 \
ULTRA_OFFLINE=1 \
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
  uv run --extra studies python studies/2026-12-06-hats-n5-6896-p654/reproduce.py
```

Plan: [plan.md](plan.md). Data provenance: [input-manifest.json](input-manifest.json). The generated machine-readable output is [discovery-summary.json](evidence/discovery-summary.json).
