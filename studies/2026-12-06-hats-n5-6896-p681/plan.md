# Exploratory Discovery Plan: Patch `hats-n5-6896-p681`

- **Date:** `2026-12-06`.
- **Mode:** Exploratory discovery; human-readable patch label p681.
- **Patch index:** `k = 680` in `studies/exploration-registry.json` (679 recorded patches at planning time).
- **Data source:** locally present ZTF DR24 HATS light-curve partition `[5, 0, 6896]`.
- **Sky cone:** center `(RA, Dec) = (158.343003°, +11.115929°)`, radius `0.08°`. Center and 72 perimeter samples map to NESTED HEALPix `[5, 0, 6896]`; registry overlap check is clear.
- **Selection:** clean ZTF `r` band (`filterid = 2`), `catflags == 0`, `hmjd < 61041.0`, at least 100 good epochs, and median magnitude 15.5–18.2.
- **Search:** frozen `periods2` version 2 with daily and lunar alias masking. Survival threshold is the sequential rule for k=680 and eligible count n: `log10 FAP < -5 - log10(680 × 681) - log10(max(n, 1))`.
- **Novelty checks:** `ULTRA_OFFLINE=1`; no external catalogue, Pan-STARRS, or ATLAS request will be made. Any survivor remains `insufficiently_checked` unless existing evidence is complete.
- **Independent validation:** no ATLAS request in this patch; surviving candidates remain unresolved without independent-survey evidence.
- **External actions:** no catalogue submissions or account creation.

This plan and reproduction script are committed before reading light curves in this cone.
