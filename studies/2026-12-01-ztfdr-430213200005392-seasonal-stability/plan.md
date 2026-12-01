# Seasonal Stability & Comparison-Star Study: `ZTFDR-430213200005392` (`catflags == 0`)

- **Date**: 2026-12-01
- **Mode**: **Exploratory / Diagnostic reanalysis** (`exploratory: true`) on already-seen ZTF DR24 `catflags == 0` photometry.
- **Cited baseline studies (untouched)**:
  - `studies/2026-12-01-ztfdr-430213200005392-catflags0/` (commit `1154933f37a71a631980632c080174b88bc8e39a`)
  - `studies/2026-12-01-ztfdr-430213200005392-gaia-id/` (commit `2fdabe0a09b5b260e9881a7dc16c430fa9902cfa`)
  - `studies/2026-12-01-ztfdr-430213200005392-independent-validation/` (commit `7cc7ae590e80f5aca420c5399bccb5e0d65284a4`)

## 1. Analysis Design

1. **Input data**: Local MD5-verified ZTF DR24 HATS partition `Norder=5/Dir=0/Npix=7831/part0.snappy.parquet` (`DOI: 10.26131/IRSA598`), `catflags == 0`, `hmjd < 61041.0` (r-band `430213200005392`, $n=560$; g-band `430113200003532`, $n=332$).
2. **Season segmentation**: Split time series at solar conjunction gaps $> 60\text{ days}$ (yielding calendar-year observing seasons 2018–2025).
3. **Seasonal stability metrics (at $P = 0.634616\text{ d}$ and $2P = 1.269232\text{ d}$)**:
   - Per season ($n \ge 15$): weighted linear least-squares Fourier fit at fixed $P$ (1st harmonic: mean mag $c_0$, amplitude $A$, phase of minimum $\phi_{\min}$ with formal covariance uncertainties) and at fixed $2P$ (2nd harmonic: $A_1(2P)$, $A_2(P)$, harmonic ratio $A_1/A_2$).
   - Per season ($n \ge 50$): independent `periods2.best_periods` blind search within each season.
   - Formal significance tests against constant-waveform null hypotheses:
     - $\chi^2$ heterogeneity tests for seasonal phase $\phi_{\min}(P)$, amplitude $A(P)$, and seasonal mean magnitude $c_0$.
     - Nested F-test / $\Delta\chi^2$ comparing a single global Fourier model (constant across all years) against a season-varying Fourier model.
4. **Comparison-star audit**:
   - Select 5 nearby comparison stars from the same HATS partition, same ZTF `fieldid` and `rcid` (same CCD quadrant), within `0.05 deg`, with `15.5 <= r_med <= 17.5` and $n(\text{catflags}==0) \ge 450$.
   - Measure each control star's forced amplitude at $P$ and $2P$, global `periods2` significance, and seasonal mean-magnitude correlation with `ZTFDR-430213200005392`.
5. **Outputs**:
   - `evidence/seasonal-stability.json`, `evidence/comparison-stars.json`
   - `plots/seasonal_phase_p.svg`, `plots/seasonal_phase_2p.svg`, `plots/seasonal_trends.svg`
   - `candidates.json` (validated via `uv run ultra candidates`; state remains `unresolved`), `report.md`.
