# Exploratory Discovery Plan: Patch `hats-n5-4341-p659`

- **Date:** `2026-12-06`.
- **Mode/index:** exploratory discovery, `k=659`, after the 658 completed registry entries.
- **Question:** does the largest geometry-only gap available in a previously downloaded ZTF DR24 HATS tile contain additional clean periodic variables under the frozen search?
- **Target:** center `(RA, Dec) = (2.94°, -4.78°)`, radius `0.08°`, NESTED HATS pixel `[5,0,4341]`. This coordinate was chosen using registry geometry only: a 0.02° grid search constrained to the existing pixel, with 72 perimeter checks, found this center's nearest prior cone center at approximately 0.232°. Registry overlap check with a 0.005° margin is clear. This is a geometry-selected exploratory sample, not a random or all-sky sample.
- **Data:** use only the already downloaded local ZTF DR24 HATS partition `[5,0,4341]`; no network requests or downloads. `ULTRA_HATS_DIR` points to the existing `.../hats/ztf_dr24` store.
- **Selection:** r band (`filterid=2`), `catflags == 0`, `HMJD < 61041.0`, at least 100 clean epochs, median r magnitude in `[15.5,18.2]`, unchanged from p658.
- **Search/statistical decision:** frozen `periods2` implementation, unchanged. For realized eligible count `n`, only the sequential family-wise threshold `log10(FAP) < -5 - log10(659 × 660) - log10(max(n,1))` decides survival. No threshold or algorithm tuning.
- **Triage/novelty:** deterministic local alias, brighter-neighbour, and clean-g checks only for survivors. `ULTRA_OFFLINE=1`; do not retry degraded external catalogue services. Any survivor without completed unrestricted catalogue screening remains `insufficiently_checked` and is ineligible for a new ATLAS request.
- **Resources/reproducibility:** all HATS data reads and computations run under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. The script is copied from p658; only patch id, HATS pixel and cone geometry change.

This plan and fixed script must be committed before reading the cone's light curves.
