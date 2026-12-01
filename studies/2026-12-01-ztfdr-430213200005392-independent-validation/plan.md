# Independent Non-ZTF Observational Validation Plan: Gaia DR3 `4408556953212027520` (`ZTFDR-430213200005392`)

- **Date**: 2026-12-01
- **Locked before reading any non-ZTF time-series photometry.**
- **Mode**: **Confirmatory validation test** (`exploratory: false` for the frozen non-ZTF test; origin discovery was exploratory).
- **Cited baseline studies (untouched)**:
  - `studies/2026-12-01-hats-exploratory-discovery/` (commit `7a2a184aa32a31df26f94cfd553095c80d79a553`)
  - `studies/2026-12-01-ztfdr-430213200005392-catflags0/` (commit `1154933f37a71a631980632c080174b88bc8e39a`)
  - `studies/2026-12-01-ztfdr-430213200005392-gaia-id/` (commit `2fdabe0a09b5b260e9881a7dc16c430fa9902cfa`)

## 1. Target Identity (Fixed from Gaia DR3)

- **Gaia DR3 `source_id`**: `4408556953212027520`
- **Coordinates**: ICRS Epoch 2016.0 `RA = 244.12348458 deg`, `Dec = +0.67438674 deg`; J2000 `RA = 244.123523 deg`, `Dec = +0.674412 deg`.
- **Magnitudes**: `G = 16.652`, `BP = 17.794`, `RP = 15.585`, `ZTF r = 16.821`, `ZTF g = 18.230`.
- **Isolation**: 0 Gaia DR3 neighbours within 17 arcsec (nearest is `25.51"` away, `G = 20.98`). For TESS (21" pixels, ~120" contamination radius), all Gaia DR3 stars within 120 arcsec will be audited.

## 2. Frozen Validation Test Conditions

- **Predicted periods from ZTF DR24 (`catflags == 0`)**:
  - Primary sinusoidal period: $P = 0.634616 \pm 0.000005\text{ d}$ ($f = 1.575756\text{ c/d}$)
  - Double-period binary alternative: $2P = 1.269232 \pm 0.000010\text{ d}$ ($f = 0.787878\text{ c/d}$)
- **Match tolerance**:
  - Blind periodogram match: `ultrastronomy.periods.match(P_nonztf, 0.634616) != "none"` (within 1% of $P$, $P/2$, or $2P$), AND explicit comparison against the survey's Rayleigh resolution $\Delta P_{\rm Ray} = P^2 / T$.
- **Quality & sample requirements per survey**:
  - Keep only finite, survey-quality-approved detections (zero quality flags / positive flux / non-saturated, documented per survey).
  - Record exact time scale (MJD, HMJD, HJD, BJD_TDB) and never silently mix time scales.
  - Minimum epochs for blind periodogram test: $n \ge 50$.
- **Acceptance criteria for `independently_supported`**:
  1. At least one independent non-ZTF survey yields $n \ge 50$ quality-filtered epochs with unambiguous source identification and bounded neighbour contamination.
  2. Running the frozen `ultrastronomy.periods2.best_periods` (blind search across the full grid, unchanged) yields $\log_{10}\text{FAP} < -3.0$ AND recovers $P = 0.634616\text{ d}$ or $2P = 1.269232\text{ d}$ within tolerance.
  3. Phase-folded light curve at the recovered period shows a coherent modulation (not driven by single outliers or schedule aliases), with amplitude and period uncertainty reported.
- **Handling non-detection / unavailability**:
  - If a survey requires credentials/account (no anonymous access), has no sky coverage, lacks epoch photometry, or has insufficient sensitivity/epochs ($n < 50$ or median photometric error too large to detect a ~0.09 mag signal), record the exact limitation and keep state as `unresolved` (never treat unavailability or low sensitivity as disproof).
  - Move to `rejected` (`not_reproduced`) only if an independent survey with $n \ge 50$ and demonstrated photometric precision sufficient to detect a 0.08–0.12 mag signal at $P$ / $2P$ shows no signal in both blind and targeted tests.

## 3. Surveys to Audit (in Priority Order)

1. **ATLAS** (Forced Photometry server / public catalogues): check anonymous availability vs account requirement.
2. **ASAS-SN** (Sky Patrol v1/v2 public API): check coverage, public access, depth at $g \approx 18.2$ / $V \approx 17.5$.
3. **TESS / TGLC** (MAST public API): check sector coverage, available light-curve products (SPOC, QLP, TGLC, etc.), and 120" neighbour contamination from Gaia DR3.
4. **Gaia DR3** (VizieR / ESA DataLink): check whether epoch photometry was released for `4408556953212027520` (`VarFlag = NOT_AVAILABLE`).
5. **Supplementary public optical archives (no account)**: Pan-STARRS1 DR2 detections (MAST API) and CRTS (if publicly reachable) for additional multi-epoch photometry checks.
