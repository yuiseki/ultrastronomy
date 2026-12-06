# Exploratory Discovery Plan: Patch `hats-n5-363-p660`

- **Date:** `2026-12-06`.
- **Mode/index:** exploratory discovery, `k=660`, after the 659 completed registry entries.
- **Question:** does a remaining compact gap in the locally available, historically high-yield Npix 363 contain a clean periodic variable under the frozen search?
- **Target:** center `(RA, Dec) = (70.1016°, +42.6500°)`, radius `0.06°`, NESTED HATS pixel `[5,0,363]`. Selection used registry geometry only on a 0.02° grid; existing patch radii were included when maximizing edge clearance. The best sampled location leaves about 0.073° between the center and the closest existing patch boundary. `check_overlap` with a 0.005° margin is clear; center and 72 perimeter samples remain in Npix 363. This is a compact spatially selected sample, not random or all-sky.
- **Data:** only the already downloaded local ZTF DR24 HATS partition `[5,0,363]`; no downloads or external API calls.
- **Selection:** unchanged r-band criteria: `filterid=2`, `catflags == 0`, `HMJD < 61041.0`, at least 100 clean epochs, median magnitude `[15.5,18.2]`.
- **Search/statistical decision:** frozen `periods2`, unchanged. For realized eligible count `n`, only the sequential threshold `log10(FAP) < -5 - log10(660 × 661) - log10(max(n,1))` decides survival. No threshold or algorithm tuning.
- **Triage/novelty:** run deterministic local alias, brighter-neighbour and clean-g checks only for survivors. `ULTRA_OFFLINE=1` prevents repeating degraded external catalogue calls. Survivors lacking a completed unrestricted catalogue search remain `insufficiently_checked` and are not eligible for a new ATLAS request.
- **Resources/reproducibility:** all local HATS reads and calculations run inside `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. The reproduction script is copied from p658; only patch id, pixel and geometry change.

Commit this fixed plan before reading the cone's light curves.
