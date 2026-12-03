# ZTF DR24 HATS patch p061

## Result

The frozen `periods2` search covered 245 eligible stars in the pre-registered, non-overlapping cone centered at (RA, Dec) = (70.200°, +42.400°), radius 0.08°. The search threshold was `log10 FAP < -10.9669`. No star crossed it, so this patch produced no flags or unresolved candidates.

The run read the local `[5, 0, 363]` HATS partition under the configured memory and CPU limits. It considered 1,014 r-band and 456 g-band objects in the cone before the strict quality, epoch-count, and magnitude filters. The cumulative search count is 28,006 and the cumulative threshold remains `log10 FAP < -10.0`.

Counts and the empty candidate list are recorded in `evidence/discovery-summary.json` and `candidates.json`. `uv run ultra candidates studies/2026-12-04-hats-n5-363-p061/candidates.json` reports `ok`.
