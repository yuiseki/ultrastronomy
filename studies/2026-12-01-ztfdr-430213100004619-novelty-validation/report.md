# Deep Novelty Validation Report: Candidate #2 `Gaia DR3 4408522284236062592` (`ZTFDR-430213100004619`)

- **Study ID**: `2026-12-01-ztfdr-430213100004619-novelty-validation`
- **Origin Patch**: `studies/2026-12-01-hats-n5-7831-p007/` (`hats-n5-7831-p007`, cumulative 5,534 stars searched)
- **Scientific State**: `unresolved` (pre-approved ATLAS Forced Photometry submitted via `studies/atlas-job-queue.json`)
- **Prior Literature Status**: `not_found_in_searched_catalogues` (0 matches in live VSX, SIMBAD, 11 targeted variability catalogues, arXiv, OpenAlex, web search; Arévalo+ 2026 = `nonvar-star` [`0.873`]. *Note: VizieR 5" full-inventory timed out during high mirror load and is recorded as not verified.*)

## 1. Key Computed Results
- **J2000 Coordinates (PM-propagated)**: `16 19 35.582 +00 42 47.01` (`244.89825842, +0.71305731`)
- **Aliases**: `Gaia DR3/DR2 4408522284236062592`, `TIC 326820886`, `2MASS J16193558+0042472`, `AllWISE J161935.56+004246.9`, `PSO 108852448982376178`
- **Gaia DR3**: `G = 16.391`, `BP-RP = 2.494`, $\varpi = 2.8304 \pm 0.0572\text{ mas}$ (S/N `49.5`, $d \approx 353\text{ pc}$), `Teff ≈ 3547 K` (M2–M3 main-sequence dwarf), `RUWE = 0.997`, **0 Gaia neighbours within `27.1"`**.
- **ZTF DR24 `catflags == 0`**:
  - `r`-band (`n = 546`): **$P = 6.180168\text{ d}$**, **$\log_{10}\text{FAP} = -39.749$**, all-time 2-harm range `16.657 – 16.720 mag` (`A = 0.063 mag`; 2022 peak `0.110 mag`).
  - `g`-band (`n = 337`): **$P = 6.183755\text{ d}$**, **$\log_{10}\text{FAP} = -9.934$**, range `18.090 – 18.170 mag` (`A = 0.080 mag`, `g > r` colour dependence consistent with cool starspots).
  - **5 Same-Field Comparison Stars**: Maximum forced amplitude at `P = 6.180 d` is **`0.0026 mag`** (~1/24 of target amplitude).
  - **8-Year Seasonal Evolution**: `0.041` (2018) -> `0.110` (2022) -> `0.049 mag` (2025) with smooth phase migration — classic **`BY:` / `ROT`** M-dwarf starspot modulation (plus occasional flare-like brightening points).
- **Live VSX (`60"`/`180"` + 6 aliases)**: `0` matches (`360"` sanity check returned 2 unrelated stars). **SIMBAD (`15"`/`60"` + 6 aliases)**: `0` matches.

## 2. Figures
![Finding chart](plots/finding-chart-archival.png)
![Phase-folded ZTF r/g](plots/phase-folded-ztf-rg.png)
![Seasonal stability](plots/seasonal-stability.png)
