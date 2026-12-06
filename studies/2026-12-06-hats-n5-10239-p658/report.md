# HATS exploratory search p658

## Result

Patch `hats-n5-10239-p658` searched 154 eligible HATS r-band light curves. No source crossed the sequential FAP threshold, so there were no flagged, rejected, or unresolved candidates. This is a negative result for this spatially selected cone only.

## Frozen plan and scope

The plan and fixed `periods2` script were committed before the cone's time series were read. The cone is centered at RA 135.0°, Dec −0.9°, radius 0.20°, in partition `[5, 10000, 10239]`. Geometry checks put its center and 72 perimeter samples in Npix 10239; the canonical registry reported no overlap with a 0.005° buffer. It was selected to fill the gap between p655, p656, and p657, so this is a spatially targeted follow-on and not a random or all-sky sample.

## Data and execution

The existing local HATS Parquet was used via the explicit `ULTRA_HATS_DIR`; no download or external catalogue request was made. The cone had 1,570 r-band and 286 g-band source rows before quality and epoch selection. The frozen r-band criteria (`filterid=2`, `catflags == 0`, HMJD < 61041, at least 100 clean epochs, median r 15.5–18.2) yielded 154 period searches. At patch index 658 the sequential threshold was `log10(FAP) < -12.82463`; the cumulative threshold remained `-10.0` after 59,197 searches. Runtime was 74.35 seconds and exit code was 0.

## Interpretation

No candidate or novelty claim follows from this patch. The existing algorithm and thresholds were unchanged. The plan, script, machine-readable summary, and empty candidate list are preserved alongside this report. Because target selection was based on spatial coverage, these results must not be generalized to the wider variable-star population.
