# Independent ATLAS validation: Gaia DR3 `4281707018268524928`

## Result

The pre-registered independent-support criterion is met in ATLAS `o` band. A blind search with the frozen `periods2.best_periods` recovered `P = 0.312284 d` (`log10(FAP) = -27.155`, 3,151 clean epochs), matching the ZTF `r`- and `g`-band period of `0.312283 d`. After 5-MAD clipping, the same ATLAS period remains, with `log10(FAP) = -61.061` (3,113 epochs). The scientific state is therefore `independently_supported`.

This result supports the periodic signal across ZTF and ATLAS. It does not establish a physical variable-star subtype or formal discovery/registration. The p146 catalogue checks found no match in the searched VSX, SIMBAD, and VizieR catalogues, but that is bounded by those searches. The 4.618-arcsecond Gaia neighbour remains a possible blending contribution; no pixel-level attribution test was performed.

## Data and quality

ATLAS Forced Photometry task [5440520](https://fallingstar-data.com/forcedphot/queue/5440520/) returned a 617,657-byte file with SHA-256 `359c99c8f4cf8e2cab1f842588d13072ef939317d687e39f95355b9fae9ba6f7`. The raw file remains outside git. It contains 4,439 parsed rows spanning MJD 57230.378–61371.200; all fall before the predeclared analysis cap of MJD 61378.0. ATLAS times are geocentric MJD (UTC); they were not mixed with ZTF HMJD.

| Band | Raw | `err == 0` | Positive magnitude/flux | S/N ≥ 5 | Clean (`dm ≤ 0.25`, `chi/N ≤ 10`) | 5-MAD | Median mag | Median `dm` | Median `mag5sig` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ATLAS `o` | 3,609 | 3,609 | 3,541 | 3,476 | 3,151 | 3,113 | 15.590 | 0.012 | 18.89 |
| ATLAS `c` | 828 | 828 | 818 | 799 | 796 | 786 | 16.671 | 0.019 | 19.48 |

## Period search and targeted fits

| Band | Blind period (d) | `log10(FAP)` | Match to 0.312283 d | After 5-MAD | Fit amplitude at P | Fit amplitude at 2P |
|---|---:|---:|---|---|---:|---:|
| ATLAS `o` | **0.312284** | **-27.155** | **exact** | 0.312284 d, -61.061 | 0.0361 mag | 0.0501 mag |
| ATLAS `c` | 0.108517 | -3.370 | none | 2.002360 d, -6.915 | 0.0304 mag | 0.0441 mag |
| Combined, demeaned `c+o` | 0.312292 | -31.524 | exact | — | — | — |

The frozen `periods2` search masks its predeclared daily and lunar alias frequencies. The `o`-band result independently passes the plan's threshold (`n ≥ 50`, `log10(FAP) < -3`, and period match); `c` does not. The `o`-band bootstrap period uncertainty is `1.2 × 10^-6 d` (80 resamples; Rayleigh resolution `2.36 × 10^-5 d`). The phase plot shows the measurements and their reported uncertainties at both `P` and `2P`.

The ZTF baseline independently found `P_r = 0.312283 d` (`log10(FAP) = -45.55`, 1,042 epochs) and `P_g = 0.312285 d` (`log10(FAP) = -7.638`, 545 epochs). The ATLAS `o`-band folded-bin amplitude is 0.046 mag. This is measurable against median single-epoch uncertainty 0.012 mag and median 5-sigma depth 18.89 mag; the target has median `o = 15.59`.

## Source attribution and state

Gaia DR3 gives the target `G = 15.772`, RUWE `0.989`. The nearest listed Gaia neighbour is 4.618 arcsec away at `G = 19.905`; its possible contribution to ATLAS's blended aperture is retained as a limitation. The independent period recovery establishes survey-level support for the signal, while pixel-level isolation and physical classification remain unverified.

The candidate history in this study and the originating p146 study now records `independently_supported`, with the ATLAS task and file hash as evidence. Catalogue novelty remains `not_found_in_searched_catalogues` and external registration remains `not_registered_in_vsx_simbad`. No VSX submission or discovery claim is made.

## Plot and evidence

- [Phase-folded ATLAS `c`/`o` measurements at P and 2P, with error bars](plots/atlas_phase_folded.svg)
- [Input manifest and SHA-256](evidence/input-manifest.json)
- [Quality cuts](evidence/atlas-quality.json)
- [Blind and targeted period results](evidence/atlas-period-analysis.json)
- [Candidate history](candidates.json)

## References and acknowledgement

- Tonry, J. L., et al. (2018), *PASP*, 130, 064505.
- Smith, K. W., et al. (2020), *PASP*, 132, 085002.
- Heinze, A. N., et al. (2018), *AJ*, 156, 241.
- Shingles, L., et al. (2021), TNS AstroNote 2021-7.

> This work has made use of data from the Asteroid Terrestrial-impact Last Alert System (ATLAS) project. The Asteroid Terrestrial-impact Last Alert System (ATLAS) project is primarily funded to search for near earth asteroids through NASA grants NN12AR55G, 80NSSC18K0284, and 80NSSC18K1575; byproducts of the NEO search include images and catalogs from the survey area. This work was partially funded by Kepler/K2 grant J1944/80NSSC19K0112 and HST GO-15889, and STFC grants ST/T000198/1 and ST/S006109/1. The ATLAS science products have been made possible through the contributions of the University of Hawaii Institute for Astronomy, the Queen's University Belfast, the Space Telescope Science Institute, the South African Astronomical Observatory, and The Millennium Institute of Astrophysics (MAS), Chile.

## Reproduction

```sh
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
  uv run python studies/2026-12-04-ztfdr-488212400034592-atlas-validation/reproduce.py
uv run ultra candidates studies/2026-12-04-ztfdr-488212400034592-atlas-validation/candidates.json
```
