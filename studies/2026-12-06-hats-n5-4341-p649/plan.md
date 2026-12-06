# Exploratory Discovery Plan: Patch `hats-n5-4341-p649`

- **Date:** `2026-12-06`.
- **Mode:** Exploratory discovery; patch index `k = 649` after p648 in `studies/exploration-registry.json`.
- **Partition:** ZTF DR24 light curves `[Norder=5, Dir=0, Npix=4341]`, reused from the local HATS store. The store is selected at execution with `ULTRA_HATS_DIR`; no raw data is copied into the repository.
- **Sky cone:** center `(RA, Dec) = (4.900000°, -4.350000°)`, radius `0.08°`. A 72-point perimeter check maps to the same NESTED HEALPix partition. The registry reports no cone overlap; nearest previous cone is separated by approximately `0.0403°` edge-to-edge.
- **Selection:** frozen r-band (`filterid=2`) pipeline, `catflags == 0`, `hmjd < 61041.0`, at least 100 clean epochs, median magnitude 15.5–18.2.
- **Search:** `periods2` v2 with the existing daily/lunar alias mask. For each eligible count `n`, the preregistered survival threshold is `log10(FAP) < -5 - log10(649 × 650) - log10(max(n, 1))`. No algorithm changes.
- **Triage:** local schedule-alias, brighter-ZTF-neighbour and clean g-band checks. Any survivor without completed all-catalogue VizieR coverage remains `insufficiently_checked`; VizieR requests are not retried while the known CDS outage persists. Existing cached evidence may be used.
- **Validation:** no candidate is declared new or confirmed by this patch. Independent-survey work requires the separate validation plan and existing queue rules.
- **Selection limits:** patch is an exploratory cone in a repeatedly sampled partition, chosen because the available partition inventory has little remaining unsearched area. Its yield is selection-biased and cannot estimate the all-sky variable-star population.
- **Reproduction:** `ULTRA_HATS_DIR` points to the existing local `ztf_dr24` store; run `reproduce.py` under the required 8 GiB memory, no-swap and 400% CPU scope. External requests are disabled for this run.

This plan and its frozen reproduction script are committed before reading the cone's light curves.
