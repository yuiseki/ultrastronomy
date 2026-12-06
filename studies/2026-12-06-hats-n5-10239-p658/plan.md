# Exploratory Discovery Plan: Patch `hats-n5-10239-p658`

- **Date:** `2026-12-06`.
- **Mode/index:** exploratory discovery, `k=658`, after the 657 completed registry entries.
- **Question:** does the previously unsearched strip between the p655, p656, and p657 cones contain additional clean, statistically significant periodic variables under the existing pipeline?
- **Target:** center `(RA, Dec) = (135.0°, -0.9°)`, radius `0.20°`, HATS Norder-5 partition `[5, 10000, 10239]`. This cone is spatially selected to fill a coverage gap and is not a random or all-sky sample. It may be chosen based on coverage geometry only; no periodogram results are used for selection.
- **Data:** use only the already downloaded, MD5-verified local ZTF DR24 HATS partition. No data transfer or external catalogue requests are planned. `ULTRA_HATS_DIR` must be set to the existing `.../hats/ztf_dr24` store.
- **Selection:** r band (`filterid=2`), `catflags == 0`, `HMJD < 61041.0`, at least 100 clean epochs, median r magnitude in `[15.5, 18.2]`. The existing p655–p657 selection is retained without tuning.
- **Search/statistical decision:** existing `periods2` implementation, unchanged. For realized eligible count `n`, only the sequential family-wise threshold `log10(FAP) < -5 - log10(658 × 659) - log10(max(n,1))` decides whether a source is a survivor. No algorithm or threshold change is allowed in this study.
- **Triage/novelty:** run only deterministic local alias, neighbour/blending, and clean-g checks for any threshold survivors. With `ULTRA_OFFLINE=1`, do not retry VizieR or other external services whose documented status is degraded; any survivor remains novelty `insufficiently_checked` and is not eligible for a new ATLAS request until a complete literature/catalogue screen is available.
- **Resources/reproducibility:** all local HATS reads and computations run inside `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. The result is exploratory and must not be generalized to the full sky. The frozen script is copied from p657; only the patch identifier and cone geometry change.

This plan and its fixed script are committed before the p658 cone is read.
