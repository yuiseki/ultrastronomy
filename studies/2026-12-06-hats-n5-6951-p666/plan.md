# Exploratory discovery plan: HATS patch p666

- **Date:** 2026-12-06.
- **Exploration sequence index:** `k=665`. Registry has 664 completed searches; p665 was an execution failure before reading any light-curve rows and is not a statistical trial. The distinct attempt label p666 records that correction.
- **Question:** does a cone in the local ZTF DR24 HATS NESTED pixel `[5,0,6951]` contain additional clean periodic variables passing the frozen `periods2` search?
- **Patch geometry:** center `(RA, Dec) = (177.50°, +11.50°)`, radius `0.16°`. Geometry selection used only the existing registry and HEALPix partition geometry. Pixel 6951 has one earlier small cone; this center is unoverlapped with a 0.005° buffer. A 2° ring sampled every 2° remains in pixel 6951. The exact `part0.snappy.parquet` file was verified to exist before this plan was committed. This is a targeted exploratory cone, not a random or representative sky sample.
- **Why this field:** the registry-only yield audit identified pixel 7832 as a promising historical candidate-record/hour region, but all geometrically available 0.08° cones in that pixel were already covered. Other downloaded partitions were checked for both an existing Parquet file and open geometry. Pixel 6951 was selected as a currently accessible, minimally explored option; its prior one-patch result is far too little evidence to predict yield.
- **Data and filters:** read only local `lc` Parquet partition `[5,0,6951]`; no download. Search r band (`filterid=2`), `catflags == 0`, `HMJD < 61041`, at least 100 clean epochs, median r `[15.5,18.2]`. The g band is used only for the existing local triage of raw flags.
- **Search and decision:** use the copied, frozen `periods2` search without parameter or algorithm changes. For realized eligible count `n`, survival requires `log10(FAP) < -5 - log10(665 × 666) - log10(max(n,1))`; this sequential threshold alone decides.
- **Follow-up:** apply local alias, brighter-neighbour and clean g-band checks only. `ULTRA_OFFLINE=1`; no retries of degraded external services. Any survivor without complete VSX, SIMBAD and unrestricted complete VizieR all-catalogue checks remains `insufficiently_checked`, is not called unknown, and is ineligible for ATLAS.
- **Resources and reproducibility:** run the real HATS read and analysis inside `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- ...`. The fixed script is copied from the p664 implementation and changes only patch ID, HATS partition and cone geometry. This plan and script are committed before reading the cone's time series.

## Interpretation limits

One targeted cone cannot establish a discovery rate or an all-sky population property. The scientific support, novelty, external registration and human-action states remain separate. A successful period flag is a lead for further checks, not a discovery.
