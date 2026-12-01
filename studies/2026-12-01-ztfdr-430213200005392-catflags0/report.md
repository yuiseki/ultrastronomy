# Validation Study: `ZTFDR-430213200005392` Zero-Flag (`catflags == 0`) Reanalysis & Harmonic Period Test

## Computed

This standalone study re-extracts the original ZTF DR24 HATS Parquet arrays (`DOI: 10.26131/IRSA598`, partition `Norder=5/Dir=0/Npix=7831`, verified against IRSA `md5sums.txt`: `OK`) for `ZTFDR-430213200005392` (r-band) and `ZTFDR-430113200003532` (g-band) with `hmjd < 61041.0`, enforcing the AAVSO/VSX R04 requirement `catflags == 0`. All earlier studies and records remain untouched.

### 1. Quality-filter audit and period search comparison

For both bands, every nonzero `catflags` value in DR24 is `32768` (bit 15: clouds/moon); no other nonzero flag bits occur. Consequently, `mask_32768` and `catflags == 0` select identical point sets (`0` additional points dropped), while removing the 54 (r) and 35 (g) flagged epochs from `unfiltered` strengthens the periodogram significance by ~3 orders of magnitude in both bands.

| Band (OID) | Filter | $n$ | `catflags` breakdown (`hmjd < 61041.0`) | Median mag | IQR mag | `periods2` $P$ (d) | `periods2` $\log_{10}\text{FAP}$ |
|---|---|---:|---|---:|---:|---:|---:|
| r (`ZTFDR-430213200005392`) | `unfiltered` | 614 | `0`: 560, `32768`: 54 | 16.8201 | 0.0633 | 0.634616 | -44.370 |
| r (`ZTFDR-430213200005392`) | `mask_32768` | 560 | `0`: 560 | 16.8210 | 0.0630 | 0.634616 | -47.226 |
| r (`ZTFDR-430213200005392`) | **`catflags == 0`** | **560** | **`0`: 560** | **16.8210** | **0.0630** | **0.634616** | **-47.226** |
| g (`ZTFDR-430113200003532`) | `unfiltered` | 367 | `0`: 332, `32768`: 35 | 18.2287 | 0.0856 | 0.634615 | -11.022 |
| g (`ZTFDR-430113200003532`) | `mask_32768` | 332 | `0`: 332 | 18.2301 | 0.0851 | 0.634615 | -14.282 |
| g (`ZTFDR-430113200003532`) | **`catflags == 0`** | **332** | **`0`: 332** | **18.2301** | **0.0851** | **0.634615** | **-14.282** |

- **Bootstrap period uncertainty (`catflags == 0`, 80 resamples, baseline 2733.7 d in r / 2728.8 d in g)**:
  - r-band: $\sigma_P = 4.5 \times 10^{-6}\text{ d}$ (Rayleigh resolution $P^2/T = 1.47 \times 10^{-4}\text{ d}$)
  - g-band: $\sigma_P = 7.1 \times 10^{-6}\text{ d}$ (Rayleigh resolution $1.48 \times 10^{-4}\text{ d}$)
- **Reference epochs (faintest model phase in r-band; $\text{HJD} = \text{HMJD} + 2400000.5$ added once)**:
  - At $P = 0.634616\text{ d}$: $\text{HMJD}_0 = 59809.079035$ ($\text{HJD}_0 = 2459809.579035$)
  - At $2P = 1.269232\text{ d}$: $\text{HMJD}_0 = 59809.076497$ ($\text{HJD}_0 = 2459809.576497$)

### 2. Comparison of $P/2$, $P$, and $2P$ (`catflags == 0`)

Weighted Fourier fits (1, 2, and 4 harmonics) and 20-bin phase curves (`catflags == 0`):

| Candidate Period | Band | F1 wRMS ($\chi^2_\nu$) | F2 wRMS ($\chi^2_\nu$) | F4 wRMS ($\chi^2_\nu$) | Binned Amplitude (mag) | Half-cycle Min Diff (mag) |
|---|---|---:|---:|---:|---:|---:|
| **$P/2$ = 0.317308 d** | r | 0.04265 (5.063) | 0.04248 (5.039) | 0.04172 (4.896) | 0.0743 | 0.0107 |
| **$P/2$ = 0.317308 d** | g | 0.06165 (2.850) | 0.06148 (2.851) | 0.06113 (2.854) | 0.0712 | 0.0375 |
| **$P$ = 0.634616 d** | r | **0.03247 (2.933)** | 0.03207 (2.873) | 0.03187 (2.857) | **0.0856** | 0.0007 |
| **$P$ = 0.634616 d** | g | **0.05313 (2.116)** | 0.05312 (2.129) | 0.05262 (2.115) | **0.1228** | 0.0046 |
| **$2P$ = 1.269232 d** | r | 0.04266 (5.063) | **0.03232 (2.917)** | 0.03192 (2.865) | **0.0921** | **0.0047** |
| **$2P$ = 1.269232 d** | g | 0.06165 (2.850) | **0.05293 (2.113)** | 0.05290 (2.137) | **0.1245** | **0.0212** |

### 3. Original phase-folded plots and artifacts

- [plots/quality_comparison_p.svg](plots/quality_comparison_p.svg): 2-cycle bright-up phase-folded curves comparing `mask_32768` vs `catflags == 0` at $P$ for r and g bands with 1-sigma error bars and 20-bin medians.
- [plots/harmonics_catflags0.svg](plots/harmonics_catflags0.svg): 2-cycle bright-up phase-folded `catflags == 0` curves at $P/2$, $P$, and $2P$ for r and g bands.
- Evidence files: [evidence/input-manifest.json](evidence/input-manifest.json), [evidence/photometry-quality.json](evidence/photometry-quality.json), [evidence/period-analysis.json](evidence/period-analysis.json), [candidates.json](candidates.json) (`uv run ultra candidates` verified: `ok`).

## Inferred

1. **The two-band periodic signal fully survives the strict VSX `catflags == 0` requirement**: All 560 r-band and 332 g-band observations in the baseline study already had `catflags == 0`. Removing the 54 (r) and 35 (g) `catflags == 32768` points improved $\log_{10}\text{FAP}$ in both bands (`-44.37 -> -47.23` in r; `-11.02 -> -14.28` in g), showing the signal is not driven by flagged cloud/moon photometry.
2. **$P/2$ (0.3173 d) is disfavoured**: Folding at $P/2$ degrades the weighted RMS from 0.0325 to 0.0427 mag in r ($\chi^2_\nu$: 2.93 to 5.06) and from 0.0531 to 0.0617 mag in g ($\chi^2_\nu$: 2.12 to 2.85).
3. **$P$ (0.6346 d) and $2P$ (1.2692 d) remain photometrically degenerate**:
   - The waveform at $P$ is nearly sinusoidal (adding 2nd–4th harmonics reduces r-band wRMS by only 0.0006 mag), with low peak-to-peak amplitude (~0.086 mag in r, ~0.123 mag in g) and red colour ($g - r \approx +1.41$ mag). This is consistent with a rotational variable (e.g., BY/ROT) at $P \approx 0.63462\text{ d}$.
   - However, folding at $2P \approx 1.26923\text{ d}$ yields an indistinguishable 2-harmonic fit ($\chi^2_\nu = 2.917$ in r, $2.113$ in g) with equal-depth minima (half-cycle difference 0.0047 mag in r, within photometric scatter), which is equally consistent with an ellipsoidal (ELL) or low-inclination contact eclipsing binary (EW) at $2P$.
4. **Period precision**: Given the bootstrap standard deviation ($\sim 5\text{–}7 \times 10^{-6}\text{ d}$), the 0.000001 d difference between r and g periods is well within statistical uncertainty; reporting beyond 5–6 decimal places is not justified.

## Not verified

- **Independent non-ZTF survey photometry**: Not yet queried (ATLAS, ASAS-SN, Gaia epoch photometry); candidate remains `unresolved`.
- **Gaia DR3 astrometry, proper motion, and archival image cutouts (finding chart)**: Not yet performed in this study (Checklist P0/P2 items remain open).
- **Seasonal phase stability and nearby comparison stars**: Not yet tested.
- **Unrestricted live VSX / SIMBAD / ATLAS / ASAS-SN catalogue checks**: Not repeated here.

## Reproduction

From the repository root, with the MD5-verified ZTF DR24 HATS partition `Norder=5/Dir=0/Npix=7831` present under `ULTRA_HATS_DIR` (default `/home/yuiseki/Workspaces/data/ultrastronomy/hats/ztf_dr24`):

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
  uv run python studies/2026-12-01-ztfdr-430213200005392-catflags0/reproduce.py
uv run ultra candidates studies/2026-12-01-ztfdr-430213200005392-catflags0/candidates.json
```
