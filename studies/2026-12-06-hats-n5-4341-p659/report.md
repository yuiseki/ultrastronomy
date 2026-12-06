# HATS exploratory search p659

## Result

Patch `hats-n5-4341-p659` searched 11 eligible HATS r-band light curves. No source crossed the sequential FAP threshold; no candidate was flagged. This is a negative result for this selected cone only.

## Frozen plan and scope

The plan and fixed script were committed as `8595d26` before reading the cone's time series. The cone is centered at RA 2.94°, Dec −4.78°, radius 0.08°, in NESTED HATS pixel `[5,0,4341]`. A geometry-only grid search selected a gap between previously searched cones; the nearest prior cone center is about 0.232° away. The center and 72 perimeter samples map to Npix 4341, and the registry overlap check with a 0.005° margin returned no overlap. The selection is spatially targeted, not random or representative of the sky.

## Data and execution

The existing local HATS Parquet partition was read through the explicit `ULTRA_HATS_DIR`; there was no download or external catalogue request. The cone contained 239 r-band and 34 g-band rows before quality and epoch selection. The unchanged criteria (`filterid=2`, `catflags == 0`, HMJD < 61041, at least 100 clean epochs, median r 15.5–18.2) yielded 11 period searches. With patch index 659, the sequential threshold was `log10(FAP) < -11.679822`; the cumulative threshold remained `-10.0` after 59,208 eligible searches. Runtime was 6.97 seconds and exit code was 0. The run was bounded by `MemoryMax=8G`, `MemorySwapMax=0`, and `CPUQuota=400%`.

## Interpretation

No candidate or novelty claim follows. The pipeline and threshold were unchanged. The period-search table is retained in the checkpoint for reproducibility; none of its 11 values approached the locked threshold. The patch does not constrain the wider variable-star population. See `plan.md`, `reproduce.py`, `evidence/discovery-summary.json`, and `candidates.json` for the fixed inputs and machine-readable result.
