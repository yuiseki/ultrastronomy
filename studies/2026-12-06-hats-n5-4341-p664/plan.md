# Exploratory Discovery Plan: Patch `hats-n5-4341-p664`

- **Date:** `2026-12-06`.
- **Mode/index:** exploratory discovery, `k=664`, after the 663 completed registry entries.
- **Question:** does the largest remaining geometry-only gap in the already downloaded ZTF DR24 HATS NESTED pixel `[5,0,4341]` contain additional clean periodic variables under the frozen search?
- **Target:** center `(RA, Dec) = (4.22°, -3.60°)`, radius `0.08°`, HATS pixel `[5,0,4341]`. Selection is based only on registry geometry: a 0.02° grid over `2.00° <= RA <= 7.00°`, `-7.00° <= Dec <= -3.00°`, constrained by `ang2pix_nest(5, RA, Dec) == 4341`, ranked by maximum great-circle distance from the 64 already registered cone centers in this HATS pixel. The chosen point has a nearest-center distance of 0.274187°; overlap check with an additional 0.005° margin returns none. This is a geometry-selected exploratory sample, not a random or all-sky sample.
- **Data:** use only the already downloaded local ZTF DR24 HATS lightcurve partition `[5,0,4341]`; no network requests or downloads. `ULTRA_HATS_DIR` points to the existing local store.
- **Selection:** r band (`filterid=2`), `catflags == 0`, `HMJD < 61041.0`, at least 100 clean epochs, median r magnitude in `[15.5,18.2]`, unchanged from p663.
- **Search/statistical decision:** frozen `periods2` implementation, unchanged. For realized eligible count `n`, only the sequential family-wise threshold `log10(FAP) < -5 - log10(664 × 665) - log10(max(n,1))` decides survival. No threshold or algorithm tuning.
- **Triage/novelty:** deterministic local alias, brighter-neighbour, and clean-g checks for survivors. Set `ULTRA_OFFLINE=1`; do not retry degraded external catalogue services. Any survivor without completed unrestricted catalogue screening remains `insufficiently_checked` and is ineligible for an ATLAS request.
- **Resources/reproducibility:** all HATS reads and computations run under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. The fixed script is copied from p659; only patch id, HATS pixel cone center and radius are specified here.

This plan was prepared after inspecting registry geometry and the p659 result, before reading the new cone's light curves.
