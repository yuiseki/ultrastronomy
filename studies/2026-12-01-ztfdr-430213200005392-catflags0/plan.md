# Robustness & Quality-Flag Validation Study: `ZTFDR-430213200005392` (`catflags == 0`)

- **Date**: 2026-12-01
- **Mode**: **Exploratory / Robustness reanalysis** (`exploratory: true`) on already-seen ZTF DR24 light curves, following `docs/aavso-vsx-requirements.md` (R04, R05, R06, R08, Section 4.1–4.2, Checklist P1).
- **Origin baseline**: Commit `7a2a184aa32a31df26f94cfd553095c80d79a553`, `studies/2026-12-01-hats-exploratory-discovery/` (untouched by this study).
- **No external submission or new network fetch**: Operates entirely offline on the MD5-verified local ZTF DR24 HATS snapshot.

## 1. Target and Input Data

- **r-band object**: `ZTFDR-430213200005392` (`objectid = 430213200005392`, `filterid = 2`)
- **g-band object**: `ZTFDR-430113200003532` (`objectid = 430113200003532`, `filterid = 1`)
- **Source**: ZTF DR24 Lightcurves HATS (`DOI: 10.26131/IRSA598`), partition `Norder=5/Dir=0/Npix=7831/part0.snappy.parquet`.
- **Time convention**: `lightcurve.hmjd` is Heliocentric Modified Julian Date (`HJD - 2400000.5`). Reference epochs reported in HJD add `2400000.5` once without re-applying heliocentric correction.
- **Time cut**: `hmjd < 61041.0` (2026-01-01, matching the baseline study); full DR24 counts are also recorded for transparency.

## 2. Planned Checks

1. **Photometric quality-flag audit (`photometry-quality.json`)**:
   - Read original `lightcurve.hmjd`, `lightcurve.mag`, `lightcurve.magerr`, and `lightcurve.catflags` arrays directly from the Parquet partition.
   - Tabulate the exact distribution of `catflags` values for both g and r bands.
   - Compare three nested selections under `hmjd < 61041.0`:
     - `unfiltered`: finite non-null epochs (all `catflags`)
     - `mask_32768`: `(catflags & 32768) == 0` (baseline study condition)
     - `catflags_zero`: `catflags == 0` (VSX R04 strict zero-flag condition)
2. **Periodogram reanalysis (`period-analysis.json`)**:
   - Run the frozen `ultrastronomy.periods2.best_periods` (and `periods.best_periods` for comparison) unchanged on each selection for both bands.
   - Compare observation counts, best period $P$, and $\log_{10}\text{FAP}$ before and after `catflags == 0`.
3. **Physical period test: $P/2$, $P$, and $2P$**:
   - Using the `catflags == 0` g and r light curves, evaluate $P/2$ (~0.3173 d), $P$ (~0.6346 d), and $2P$ (~1.2692 d) via:
     - Multi-harmonic Fourier fits (1st, 2nd, 4th harmonics): weighted RMS and reduced $\chi^2$.
     - Phase-binned light curves (20 bins over $[0, 1)$): representative bright/faint extrema (avoiding raw outliers), peak-to-peak amplitude, primary vs secondary minimum depth difference at $2P$, and rise-time asymmetry at $P$.
     - Period uncertainty estimate from bootstrap resampling (200 iterations on `catflags == 0` r-band) and analytic baseline bound.
4. **Original phase-folded plots (`plots/`)**:
   - Generate original SVG plots showing two full cycles (`phase` 0.0–2.0), magnitude axis bright-up, with 1-sigma error bars:
     - `plots/quality_comparison_p.svg`: `mask_32768` vs `catflags == 0` folded at $P$ for both r and g.
     - `plots/harmonics_catflags0.svg`: `catflags == 0` r and g light curves folded at $P/2$, $P$, and $2P$.
5. **Candidate state**:
   - Record updated `candidates.json` validated by `uv run ultra candidates`. Because both g and r come from ZTF (same telescope), the object remains `unresolved` pending non-ZTF survey validation.
