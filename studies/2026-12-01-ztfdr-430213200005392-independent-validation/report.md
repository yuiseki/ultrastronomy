# Independent Non-ZTF Validation Report: Gaia DR3 `4408556953212027520` (`ZTFDR-430213200005392`)

## Computed

This standalone study executes the pre-registered non-ZTF validation plan in [plan.md](plan.md) (frozen before reading any non-ZTF time-series data). All earlier studies and records remain untouched.

### 1. Survey availability, coverage, and catalogue audit

| Survey / Archive | Access / Coverage | Result | Evidence |
|---|---|---|---|
| **ATLAS Forced Photometry** | `HTTP 403` (account/token required; anonymous access not permitted) | No light curve obtained; Heinze et al. (2018) variable catalogue (`J/AJ/156/241/table4`, 10") = **0 matches** | [survey-availability.json](evidence/survey-availability.json) |
| **ASAS-SN** | Precomputed Sky Patrol table = **0 entries** ($g = 18.23$ is near/below typical ASAS-SN limit) | No light curve obtained; ASAS-SN variable catalogue (`II/366/catv2021`, 17") = **0 matches** | [survey-availability.json](evidence/survey-availability.json) |
| **TESS / TGLC** | MAST `TESSCut` = **`[]` (0 sectors)** | Target (`RA=244.1235, Dec=+0.6744`) falls outside TESS sector coverage; no SPOC/QLP/TGLC light curve exists | [survey-availability.json](evidence/survey-availability.json) |
| **Gaia DR3 Epoch Photometry** | `VarFlag = NOT_AVAILABLE`, `I/358/varisum` = 0 | Not included in Gaia DR3 released epoch photometry (and ESA DataLink returned HTML maintenance page) | [survey-availability.json](evidence/survey-availability.json) |
| **NEOWISE-R** (IRSA TAP, 3.4 $\mu$m W1) | `HTTP 200`, 288 raw / **281 clean** epochs (`qual_frame>0, saa_sep>0, moon_masked=0`) | Blind `periods2`: $P = 0.257625\text{ d}$, $\log_{10}\text{FAP} = -0.003$ (**no detection**, `match = none`) | [survey-availability.json](evidence/survey-availability.json) |
| **Pan-STARRS1 DR2** (MAST, g/r/i/z/y) | `HTTP 200`, 84 raw / **81 clean** detections within 1.0" and $S/N \ge 5$ (MJD, 2010–2014) | `g: 12, r: 18, i: 23, z: 16, y: 12`; blind `periods2` on combined demeaned series ($n=81$): $\log_{10}\text{FAP} = 0.0$ (**no blind recovery**, `match = none`) | [independent-analysis.json](evidence/independent-analysis.json) |

### 2. Pan-STARRS1 DR2 band-by-band and targeted harmonic analysis

| PS1 Band | $n$ | Median mag | Median err (mag) | IQR (mag) | F1 at $P = 0.634616\text{ d}$: wRMS (mag) | F1 Amplitude (mag) | $\Delta\chi^2$ ($\chi^2_\nu$) |
|---|---:|---:|---:|---:|---:|---:|---:|
| g | 12 | 18.1562 | 0.0115 | 0.0427 | 0.01958 | 0.0415 | 19.35 (3.62) |
| r | 18 | 16.9289 | 0.0054 | 0.0479 | 0.05073 | 0.1042 | 682.03 (104.2) |
| i | 23 | 16.0366 | 0.0035 | 0.0590 | 0.08050 | 0.0506 | 681.18 (601.0) |
| z | 16 | 15.5735 | 0.0044 | 0.0269 | 0.02052 | 0.0186 | 40.57 (27.0) |
| y | 12 | 15.3349 | 0.0065 | 0.0597 | 0.02965 | 0.0365 | 33.89 (27.9) |
| **Combined (demeaned)** | **81** | 0.0000 | 0.0052 | — | **0.06384** ($P$) / **0.06366** ($2P$) | **0.0437** ($P$) / **0.0493** ($2P$) | **896.5** ($P$) / **981.2** ($2P$) |

- **Original plot**: [plots/ps1_phase_folded.svg](plots/ps1_phase_folded.svg) (2-cycle bright-up phase-folded PS1 DR2 multi-band demeaned photometry at $P$ and $2P$ with 1-sigma error bars).
- **Candidate state**: [candidates.json](candidates.json) (`uv run ultra candidates` passes: `ok`). Because neither NEOWISE-R W1 nor Pan-STARRS1 DR2 met the pre-registered blind recovery criterion ($\log_{10}\text{FAP} < -3.0$ matching $P$ or $2P$), the candidate **remains `unresolved`** (not promoted to `independently_supported`, and not rejected).

## Inferred

1. **No independent period confirmation was achieved from currently accessible anonymous archives**: TESS has 0 sector coverage, ATLAS forced photometry requires a human account (`HTTP 403`), ASAS-SN has 0 precomputed entries at $g \approx 18.2$, and Gaia DR3 did not release epoch photometry (`VarFlag = NOT_AVAILABLE`).
2. **Pan-STARRS1 DR2 independently shows excess optical scatter, but lacks cadence/power for blind period recovery**: Across 2010–2014, PS1 single-epoch photometry shows optical scatter (IQR `0.043–0.059 mag` in g/r/i) that is 4–15 times larger than formal photometric uncertainties (`0.0035–0.0115 mag`), consistent with genuine intrinsic variability; however, with only 12–23 sparse epochs per band taken 4–10 years before ZTF (and possible starspot phase drift if ROT/BY), blind period recovery fails ($\log_{10}\text{FAP} = 0.0$).
3. **NEOWISE-R W1 non-detection is not a refutation**: In the 3.4 $\mu$m W1 band, cool starspot modulation on an early-M dwarf is substantially lower in amplitude than in optical g/r, while single-exposure W1 uncertainties are comparable to or larger than the expected infrared amplitude.
4. **Clear next step for human-assisted independent validation**: Because the star has **0 Gaia DR3 neighbours within 17"** (`studies/2026-12-01-ztfdr-430213200005392-gaia-id/`) and sits at $r = 16.82$ (well inside ATLAS c/o 11–18 mag sensitivity), **ATLAS Forced Photometry** (retrieved via a human researcher's registered account) is the single highest-value independent dataset to confirm or refute the $P = 0.634616\text{ d}$ / $2P = 1.269232\text{ d}$ period.

## Not verified

- **ATLAS c/o forced photometry**: Requires personal authentication (`HTTP 403`); not retrieved autonomously per project policy.
- **ASAS-SN Sky Patrol v2 on-demand forced photometry**: Not requested; precomputed table had 0 entries and $g = 18.23$ is near the survey limit.
- **ZTF seasonal phase stability (year-by-year phase drift check)** and **archival PS1/DSS pixel cutouts**: Not performed in this study.
- **Time-scale conversion of PS1 MJD to HMJD/HJD**: PS1 `obsTime` is geocentric MJD (differing from HMJD by up to $\pm 0.0058\text{ d}$, ~0.9% of $P$), which was kept explicitly as MJD without silent mixing.

## Reproduction

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
  uv run python studies/2026-12-01-ztfdr-430213200005392-independent-validation/reproduce.py
uv run ultra candidates studies/2026-12-01-ztfdr-430213200005392-independent-validation/candidates.json
```
