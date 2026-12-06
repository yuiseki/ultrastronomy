# Exploratory Discovery Plan: Patch `hats-n5-10728-p651`

- **Date:** `2026-12-06`.
- **Mode/index:** post-hoc coverage-informed exploratory target selection followed by a frozen confirmatory period search; `k = 651` after p650 in the canonical registry. The p650 cone at RA 239°, Dec −32° had no object rows. A separate bounded object-position histogram (no periods or magnitudes inspected) showed records concentrated near RA 239.7–240.1°, Dec −31.3 to −31.0°. The 0.1° bin at RA 239.9–240.0°, Dec −31.2 to −31.1° contained 1,115 `filterid=1` and 719 `filterid=2` rows. This data-dependent site choice is exploratory and selection-biased; no signal outcome informed it.
- **Data source/partition:** locally available ZTF DR24 HATS light curves `[Norder=5, Dir=10000, Npix=10728]`; input checksum and source are in p650's `evidence/input-manifest.json`. No further data download.
- **Sky cone:** center `(RA, Dec)=(239.900000°, -31.200000°)`, radius `0.08°`. Center and 72 perimeter samples map to the same partition; the canonical registry returns no overlap.
- **Selection:** frozen r band (`filterid=2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 clean epochs, median magnitude 15.5–18.2.
- **Search:** frozen `periods2` v2 with existing daily/lunar alias mask. For each eligible count `n`, require `log10(FAP) < -5 - log10(651 × 652) - log10(max(n,1))`. No algorithm changes.
- **Checks:** local alias, brighter-ZTF-neighbour and clean g-band checks. Execute with `ULTRA_OFFLINE=1`; do not retry external catalogue APIs during the known incomplete/degraded state. Any survivor without a complete unrestricted all-catalogue search remains `insufficiently_checked`; no novelty claim and no ATLAS queue action.
- **Limits:** because the center was selected using a post-hoc HATS row-density histogram, the yield is exploratory and cannot estimate sky-wide performance. The histogram uses positions and band row counts only, not light-curve values, periods, magnitudes or candidate status.
- **Resources:** run the real time-series computation with `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`.

This plan and the search script are committed before opening the p651 cone's light curves.
