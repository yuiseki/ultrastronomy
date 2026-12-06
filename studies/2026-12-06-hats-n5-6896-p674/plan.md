# Exploratory discovery plan: HATS patch p674

- **Date:** 2026-12-06.
- **Patch label / sequential index:** `p674` / `k=673` (672 completed patches currently in the canonical registry).
- **Question:** does the geometrically symmetric, non-overlapping cone on the other side of the sparse HATS NESTED pixel `[5,0,6896]` contain clean periodic sources that pass unchanged `periods2` screening?
- **Selection rationale:** use the existing local partition only. The 0.10° center grid and 0.28° radius geometry scan recorded for p673 identified 65 centers whose spherical perimeter remains in Npix 6896 and avoids all recorded cones with a 0.005° buffer. The maximum-clearance selection had an exact symmetric tie: p673 used RA 158.10°, so this patch uses the other tied center `(RA, Dec)=(156.90°, +10.50°)` to sample a distinct cone. It has 0.579° minimum clearance from existing Npix 6896 patch boundaries. This is adaptive geometry sampling, not a random sky sample; no time-series measurements are used in this choice.
- **Data availability:** use only `lc/dataset/Norder=5/Dir=0/Npix=6896/part0.snappy.parquet`, already present locally. No download.
- **Selection:** r band (`filterid=2`), `catflags == 0`, HMJD < 61041, at least 100 clean epochs, median r in [15.5,18.2] inclusive. Clean g-band curves are only used in existing local triage.
- **Analysis and decision:** frozen `periods2`, alias/schedule, brighter-neighbour and g-band checks. With eligible count `n`, a curve crosses the sequential threshold only if `log10(FAP) < -5 - log10(673 × 674) - log10(max(n,1))`. No changes to algorithm, thresholds or filters after opening the time series.
- **External services:** `ULTRA_OFFLINE=1`; no catalogue, PS1, or ATLAS requests. Any survivor without complete novelty evidence remains `insufficiently_checked`.
- **Limitations:** the adaptive geometry-selected cone cannot estimate the broader population. Nearby cones may share ZTF observing cadence, so similar alias behavior would be correlated rather than an independent replication. FAP calibration remains unresolved.
- **Reproducibility/resources:** commit the plan and fixed script before reading time-series values. Run under the repository's 8 GiB / 400% CPU `systemd-run` scope and store compact results only.
