# Deep Novelty Validation Report: Gaia DR3 `4408609661049194368` (`ZTFDR-430213100003325`)

- **Study ID**: `2026-12-01-ztfdr-430213100003325-novelty-validation`
- **Origin Patch**: `studies/2026-12-01-hats-n5-7831-p006/` (`hats-n5-7831-p006`, cumulative 4,662 stars searched)
- **Candidate Scientific State**: **`unresolved`** (queued as **`HQ-002`** in `HUMAN_QUEUE.md` for human-approved ATLAS Forced Photometry independent validation; **Priority #1 candidate for the first VSX submission slot**)
- **Prior Literature Status**: **`not_found_in_searched_catalogues`** (0 prior variability, period, or classification reports across all queried catalogues; Arévalo et al. 2026 explicitly classified it as `nonvar-star`)
- **External Registration Status**: **`not_registered_in_vsx_simbad`**

---

## 1. Computed Evidence

### 1.1 Identity, Astrometry & Physical Properties

- **Gaia DR3 / DR2 `source_id`**: `4408609661049194368`
- **Cross-matched Aliases**: `TIC 270573075`, `2MASS J16212618+0048449`, `AllWISE J162126.18+004845.0`, `PSO 108972453592214595`, `ZTFDR-430213100003325` (*r*), `ZTFDR-430113100002355` (*g*)
- **ICRS Epoch 2016.0**: `RA = 245.35910016 deg`, `Dec = +0.81250794 deg`
- **J2000.0 (PM-propagated, shift `0.147"`)**: **`16 21 26.193 +00 48 44.98`** (`245.35913871, +0.81249434`)
- **Proper Motion**: `pmRA = -8.674 mas/yr`, `pmDE = +3.061 mas/yr`
- **Parallax & Distance**: $\varpi = 2.2277 \pm 0.0704\text{ mas}$ (S/N = `31.6`, $d \approx 449\text{ pc}$)
- **Photometry & Stellar Parameters**: `G = 16.432`, `BP-RP = 1.846`, $M_G \approx 8.17$, `Teff ≈ 4169 K` (late-K main-sequence dwarf), `RUWE = 0.941`, `VarFlag = NOT_AVAILABLE`
- **Neighbour Isolation**: **0 Gaia DR3 neighbours within `17.4"`** (nearest `G = 20.02` at `17.4"`, next `G = 19.10` at `19.0"`). Visually confirmed isolated on real DESI Legacy Surveys DR10 (`3'×3'`) and Pan-STARRS1 `gri` (`1'×1'`) images.

### 1.2 Zero-Prior Literature & Catalogue Verification (`2026-12-01T12:49Z–12:50Z`)

| Source | Scope | Matches | Notes |
|---|---|---:|---|
| Live AAVSO VSX (no `max_oid`) | `60"` & `180"` cones + 6 aliases (`api.object`) | **0** | `360"` sanity check returned 1 unrelated VSX star, confirming live API works |
| SIMBAD (CfA TAP) | `15"` & `60"` cones + 6 aliases | **0** | Not listed in SIMBAD |
| VizieR 11 classical variability tables | `B/vsx/vsx`, `B/gcvs/gcvs_cat`, Chen+2020, Heinze+2018, ASAS-SN v2.1, Gaia DR3 `varisum`/`vrmod`, Lu+2022 | **0** | All 0 matches |
| Arévalo et al. (2026) `J/A+A/705/A247/catalog` | 2 ZTF *g* fields (`0.08"` & `0.12"`) | **Classified as `nonvar-star`** | `predInitClass = nonvar-star` (`0.727` / `0.947`), `predVarClass = None` (not reported as variable) |
| VizieR 5" All-Catalogue Inventory | All 36 VizieR tables containing this star | **0 variability reports** | Astrometry/photometry tables only |
| arXiv API & OpenAlex API | Gaia DR3 ID, ZTF OID, TIC, 2MASS, AllWISE | **0** | All 0 matches |
| Web search (`site:ui.adsabs.harvard.edu` & general) | Gaia DR3 ID, TIC, 2MASS, AllWISE | **0** | No individual-object paper found |
| NASA ADS API v1 (unauth) | `"4408609661049194368"` | **Unavailable (HTTP 401)** | Requires personal token; recorded honestly as not verified |

### 1.3 ZTF DR24 `catflags == 0` Multi-Band, Seasonal & Comparison-Star Analysis

- **ZTF `r`-band** (`n = 545`): **$P = 0.663738\text{ d}$**, **$\log_{10}\text{FAP} = -40.324$** (exceeds cumulative Bonferroni `-9.0` by >31 orders of magnitude). All-time 2-harmonic range: `16.382 – 16.453 mag` (`A = 0.070 mag`).
- **ZTF `g`-band** (`n = 340`): **$P = 0.663738\text{ d}$** (exact 6-decimal match), **$\log_{10}\text{FAP} = -7.935$**. All-time 2-harmonic range: `17.691 – 17.747 mag` (`A = 0.056 mag`), phase-aligned with `r`.
- **Reference Minimum-Light Epoch**: `HJD 2459804.12001` (2-harmonic minimum).
- **8-Year Seasonal Starspot Cycle (ZTF `r`, 2018–2025)**:
  - Amplitude evolves smoothly by **3×**: `2018: 0.043` → `2019: 0.037` → `2020: 0.050` → `2021: 0.074` → **`2022: 0.111`** → `2023: 0.103` (with `-0.16` cycle phase shift and `-0.02 mag` mean dimming) → `2024: 0.087` → `2025: 0.075 mag`.
  - Folding at `2P = 1.327476 d` shows two symmetric halves without distinct Min I / Min II depths.
- **5 Same-Field Comparison Stars** (`r = 16.0–16.8`, `n >= 500`, `30"–5'` away): Maximum forced amplitude at `P = 0.663738 d` is **`0.0094 mag`** (~1/8 to 1/12 of target amplitude), ruling out common photometric systematics.
- **Anonymous Independent Archive (Pan-STARRS1 DR2)**: Only `3` individual detections in MAST (`objID 108972453592214595`), insufficient for period recovery.

---

## 2. Inferred Physical Nature & Next Action

- **Physical Interpretation**: Strongly favours a **rotational starspot variable (`BY:` / `ROT`)** on a late-K main-sequence dwarf (`Teff ≈ 4169 K`, `d ≈ 449 pc`, `RUWE = 0.941`). Unlike `Gaia DR3 4408556953212027520` (`HQ-001`), this star has **zero prior variability reports anywhere in our searched catalogues** (even Arévalo et al. 2026 classified it as `nonvar-star`), and is **0.4 mag brighter (`G = 16.43`)** with complete isolation within `17.4"`.
- **Action**: Queued as **`HQ-002` (High Priority — #1 candidate for first VSX submission slot)** in `HUMAN_QUEUE.md` for human-approved ATLAS Forced Photometry (`c`/`o` bands) independent validation.

---

## 3. Figures

![Finding chart](plots/finding-chart-archival.png)
![ZTF r/g phase-folded light curves](plots/phase-folded-ztf-rg.png)
![Seasonal stability](plots/seasonal-stability.png)
