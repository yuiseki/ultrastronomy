# Exploratory discovery plan: HATS patch p665

- **Date:** 2026-12-06.
- **Mode and index:** exploratory HATS search, `k=665`, following 664 completed registry entries.
- **Question:** does one unsearched cone in the already downloaded ZTF DR24 HATS NESTED pixel `[5,0,6087]` contain clean periodic variables passing the frozen `periods2` search?
- **Patch geometry:** center `(RA, Dec) = (92.96°, +25.94°)`, radius `0.08°`. This point was selected from registry geometry and HEALPix geometry only: pixel 6087 has no prior patch records; the 0.02° grid point lies well inside the pixel (a 0.8° sampled ring remains in the same pixel), and the registry overlap check with a 0.005° margin is empty. The local partition directory is already present. This is a targeted first coverage of an available tile, not a random or representative sky sample.
- **Pre-search evidence used for choosing the partition:** the retrospective registry-only yield audit ranked NESTED pixel 7832 highest on recorded candidate records per historical compute hour, but inspection of registry geometry found no unoverlapped 0.08° cone there. Pixel 6087 was selected because its partition is already local and entirely unrepresented in the registry. Its historical candidate yield is unknown; selection is based on data availability and coverage, not a claim of expected high yield.
- **Data and filters:** read only local `lc` Parquet partition `[5,0,6087]`; no download. Search r band (`filterid=2`), `catflags == 0`, `HMJD < 61041`, at least 100 clean epochs, median r `[15.5,18.2]`. The g band is used only for frozen local triage of raw threshold flags.
- **Search and decision:** use the committed unchanged `periods2` script. For realized eligible count `n`, survival requires `log10(FAP) < -5 - log10(665 × 666) - log10(max(n,1))`; this sequential rule alone decides. Do not tune period ranges, filters, or thresholds after seeing these time series.
- **Follow-up:** local alias, brighter-neighbour, and clean g-band checks only. Run with `ULTRA_OFFLINE=1`; do not repeat degraded catalogue APIs. Any survivor stays `insufficiently_checked` until VSX, SIMBAD, and an unrestricted complete VizieR all-catalogue cone search succeed. No ATLAS request is permitted under incomplete novelty.
- **Resources and reproducibility:** execute real HATS reads and analysis under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- ...`. The fixed script is copied from the p664 implementation and changes only patch identity, partition, and cone center; code and this plan are committed before the HATS time series are read.

## Interpretation limits

This single geometry-selected cone cannot estimate an all-sky rate. A period flag is not a new-star discovery: scientific support, catalogue novelty, external registration, and human action remain separate states. Failed external checks are not evidence of novelty.
