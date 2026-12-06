# p652 cone coverage diagnostic plan

- **Date:** 2026-12-06.
- **Question:** Did p652 have no HATS objects in its cone, or did rows exist but fail its clean-epoch selection?
- **Scope:** Only the already-verified local HATS partition `[6,20000,28846]`, and only the p652 cone's bounding box plus exact great-circle filter. No other region, partition or external service is read.
- **Procedure:** For filterids 1 and 2, count object rows in the p652 cone, rows with finite non-null measurements, finite epochs surviving `catflags == 0` and `hmjd < 61041`, and objects with ≥20 or ≥100 such epochs. For sources with ≥100, count those whose median clean magnitude lies in [15.5,18.2]. Match the p652 extraction's per-band cone radius (0.08° for filterid 2; 0.083° for filterid 1). Do not calculate periods/FAP, output IDs or retain measurements.
- **Interpretation:** This post-hoc diagnostic explains one already-run cone only. It does not change p652 eligibility, claim a pipeline defect, or estimate survey-wide cadence.
- **Resources:** Run the single-partition real-data query under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`; use existing `ULTRA_HATS_DIR`. Output aggregate counts only.

This diagnostic plan is committed before querying the cone rows.
