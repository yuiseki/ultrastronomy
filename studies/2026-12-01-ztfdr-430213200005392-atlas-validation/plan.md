# Independent ATLAS Validation Plan: Gaia DR3 `4408556953212027520` (`ZTFDR-430213200005392`, Task 5424357)

- **Date**: 2026-12-01
- **Locked before reading ATLAS Task 5424357 output data.**
- **Mode**: **Confirmatory independent validation** (`exploratory: false`), directly executing the pre-registered criteria in `studies/2026-12-01-ztfdr-430213200005392-independent-validation/plan.md` (commit `7cc7ae590e80f5aca420c5399bccb5e0d65284a4`).
- **Cited baseline studies (untouched)**:
  - `studies/2026-12-01-hats-exploratory-discovery/` (`7a2a184`)
  - `studies/2026-12-01-ztfdr-430213200005392-catflags0/` (`1154933`)
  - `studies/2026-12-01-ztfdr-430213200005392-gaia-id/` (`2fdabe0`)
  - `studies/2026-12-01-ztfdr-430213200005392-independent-validation/` (`7cc7ae5`)
  - `studies/2026-12-01-ztfdr-430213200005392-seasonal-stability/` (`3b01ca4`)

## 1. Input Provenance

- **ATLAS Forced Photometry Task**: `5424357` (`https://fallingstar-data.com/forcedphot/queue/5424357/`)
- **Parameters**: `ra = 244.123523`, `dec = +0.674412` (Gaia DR3 J2000), `mjd_min = 57800.0`, `mjd_max = 61041.0`, `use_reduced = true`.
- **Local immutable storage (outside git)**: `/home/yuiseki/Workspaces/data/ultrastronomy/atlas/job5424357.txt` (SHA-256 checksum recorded in `evidence/input-manifest.json`; raw survey data not committed to git).
- **Time scale**: ATLAS `MJD` (geocentric MJD, UTC). Note that ZTF DR24 HATS uses `HMJD` (heliocentric MJD, differing by up to $\pm 0.0058\text{ d}$). Time scales are kept explicit and never silently mixed; for phase alignment against ZTF, the heliocentric light-time offset is evaluated explicitly.

## 2. Pre-registered Quality Cuts & Validation Tests

1. **Band-by-band (`c` and `o`) quality audit (`evidence/atlas-quality.json`)**:
   - Inspect raw counts, `err == 0` counts, positive detection counts (`m > 0`, `dm > 0`, `uJy > 0`, `duJy > 0`, `uJy/duJy >= 5`), `chi/N` distribution, `mag5sig` sensitivity distribution, and outlier trimming (`|m - median| <= 5 * MAD` sensitivity check recorded separately from base clean cut).
   - Primary clean cut: `err == 0`, `m > 0`, `dm > 0`, `dm <= 0.25`, `uJy > 0`, `duJy > 0`, `uJy / duJy >= 5.0`, `chi/N <= 10.0`.
2. **Blind periodogram search (`evidence/atlas-period-analysis.json`)**:
   - Run the frozen `ultrastronomy.periods2.best_periods` unchanged on clean `o`-band ($n \ge 50$) and clean `c`-band ($n \ge 50$) light curves independently (and on `c+o` demeaned combined series as a secondary diagnostic).
   - **Pre-registered support criterion for `independently_supported`**: At least one ATLAS band (`o` or `c`) with $n \ge 50$ passes blind `periods2.best_periods` with $\log_{10}\text{FAP} < -3.0$ AND `periods.match(P_atlas, 0.634616) != "none"` (within 1% of $P = 0.634616\text{ d}$, $P/2$, or $2P = 1.269232\text{ d}$).
3. **Targeted validation at $P = 0.634616\text{ d}$ and $2P = 1.269232\text{ d}$**:
   - Weighted Fourier fits (1st and 2nd harmonics) at $P$ and $2P$, 20-bin phase curves, peak-to-peak amplitude comparison against ZTF g/r (`0.123 / 0.086 mag`), bootstrap period uncertainty, and season-by-season amplitude check (to test whether the 2021 high-amplitude / 2022 low-amplitude starspot cycle seen in ZTF is also visible in ATLAS!).
4. **Sensitivity & neighbour contamination**:
   - Summarize `mag5sig` and median `dm` per band vs expected ~0.08–0.12 mag amplitude.
   - Cite Gaia DR3 30" audit (`0` neighbours within ATLAS's indicative 7" contamination radius; nearest neighbour at `25.51"`, `G = 20.98`).
5. **Original plots (`plots/`)**:
   - `plots/atlas_phase_folded.svg`: 2-cycle bright-up phase-folded `o`-band and `c`-band light curves at $P$ and $2P$ with 1-sigma error bars and binned medians.
   - `plots/atlas_vs_ztf_seasons.svg`: Season-by-season amplitude comparison between ATLAS `o`-band and ZTF `r`-band (2018–2025).
6. **Candidate state update (`candidates.json`)**:
   - Promote `unresolved -> independently_supported` (citing the public ATLAS Task URL and SHA-256) **only if** the pre-registered blind support criterion holds. Otherwise keep `unresolved` (or `rejected:not_reproduced` only if sensitivity is demonstrably sufficient and both blind and targeted tests fail).
