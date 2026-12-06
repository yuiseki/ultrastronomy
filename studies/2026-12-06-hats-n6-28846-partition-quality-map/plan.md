# Exploratory partition quality map plan: HATS Npix 28846

- **Date:** 2026-12-06.
- **Question:** Where, if anywhere, does this already-downloaded Norder-6 partition have r-band curves meeting the frozen quality and epoch requirements, given p652's cone had no HATS rows?
- **Scope:** The single local partition `[6,20000,28846]`, `filterid=2`. No new download, external request, period/FAP search or source-level candidate review.
- **Procedure:** Stream all rows and measurement arrays in that partition. For each object compute finite non-null epochs and clean epochs under `catflags == 0`, `hmjd < 61041`; count objects with ≥20 and ≥100 clean epochs and median clean magnitude 15.5–18.2. Aggregate by 0.2° RA/Dec bins. Do not retain identifiers or measurement values.
- **Interpretation:** This is a post-hoc, exploratory spatial quality map prompted by p652's empty cone. Its location selection is data-dependent. It can identify whether a further cone in this partition is operationally useful; it cannot estimate survey-wide performance. Any later periodicity search gets its own fixed cone plan committed before reading those time series for periods.
- **Resources:** Run through existing `ULTRA_HATS_DIR` and under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`.

This diagnostic plan is committed before the full-partition quality inventory.
