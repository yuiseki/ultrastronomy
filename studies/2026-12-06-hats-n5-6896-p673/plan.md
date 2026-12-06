# Exploratory discovery plan: HATS patch p673

- **Date:** 2026-12-06.
- **Patch label / sequential index:** `p673` / `k=672` (671 completed patches currently in the canonical registry).
- **Question:** does a second non-overlapping cone in the locally available ZTF DR24 HATS NESTED pixel `[5,0,6896]` contain clean periodic sources that pass the unchanged `periods2` sequential screen?
- **Selection rationale:** the existing local Parquet partition was verified by path presence only. A geometry-only grid at 0.10° spacing over RA 150.0–161.0°, Dec +10.0–12.6° tested centers in Npix 6896 against all recorded cones with a 0.005° buffer. A 0.28° cone at `(RA, Dec)=(158.10°, +10.50°)` is among 65 grid centers whose 72-point spherical perimeter (5° spacing) stays in Npix 6896 and does not overlap any recorded cone; it maximizes clearance within this tested grid (minimum clearance from existing Npix 6896 circle boundaries 0.579°; tied with the symmetric center at RA 156.90°). The higher-RA member of the exact tie is used by the deterministic tie rule. No time-series values were inspected during selection.
- **Data availability:** use only the already-present `lc/dataset/Norder=5/Dir=0/Npix=6896/part0.snappy.parquet`; no download.
- **Selection:** r band (`filterid=2`), `catflags == 0`, HMJD < 61041, at least 100 clean epochs, median r in [15.5,18.2] inclusive. Clean g-band curves are only used for the existing local triage.
- **Analysis and decision:** frozen `periods2`, alias/schedule, brighter-neighbour and g-band checks. Once eligible count `n` is measured, a curve crosses the sequential threshold only if `log10(FAP) < -5 - log10(672 × 673) - log10(max(n,1))`. No changes to algorithm, thresholds or filters after opening the time series.
- **External services:** `ULTRA_OFFLINE=1`; no catalogue, PS1, or ATLAS requests. Any survivor without completed required novelty evidence remains `insufficiently_checked`.
- **Limitations:** adaptive, geometry-selected local cone; results do not generalize to the sky. The FAP is not calibrated for correlated HATS noise.
- **Reproducibility/resources:** commit this plan and fixed script before reading time-series values. Run under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Store compact results only.
