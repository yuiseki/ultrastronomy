# Independent ATLAS validation: Gaia DR3 `4281770583784770560`

## Result

ATLAS does **not** meet the pre-registered independent-support criterion for `ZTFDR-488212100018457`. The blind `periods2.best_periods` search returns `0.798447 d` in `o` and `0.234820 d` in `c`, neither matching the ZTF period `1.723534 d` or its tested half/double. The candidate therefore remains `unresolved`; this result does not justify either independent support or rejection as `not_reproduced`.

The targeted fit at the ZTF period has small fitted amplitudes (0.033 mag in `o`, 0.054 mag in `c`) relative to single-epoch median uncertainties (0.039 and 0.082 mag), and the blind search prefers other periods. More evidence is needed to decide whether the ZTF signal is absent from ATLAS or diluted/affected by cadence and blending.

## Data and quality

ATLAS Forced Photometry task [5440411](https://fallingstar-data.com/forcedphot/queue/5440411/) returned a 674,635-byte file with SHA-256 `948a32d1f32fd25e12324c6415a27a5a49a8bc0e4f0308e84f129b9f957336e4`. The raw file remains outside git. It contains 4,849 parsed rows from MJD 57230.378 to 61371.200. ATLAS timestamps are geocentric MJD (UTC); they were not mixed with ZTF HMJD.

| Band | Raw | `err == 0` | Positive magnitude/flux | S/N ≥ 5 | Clean (`dm ≤ 0.25`, `chi/N ≤ 10`) | 5-MAD | Median mag | Median `dm` | Median `mag5sig` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ATLAS `o` | 3,948 | 3,948 | 3,830 | 3,573 | 3,344 | 3,265 | 17.019 | 0.039 | 18.98 |
| ATLAS `c` | 899 | 899 | 805 | 697 | 686 | 678 | 18.461 | 0.082 | 19.51 |

## Period analysis

| Band | Blind period (d) | `log10(FAP)` | Match to ZTF P | After 5-MAD | Targeted amplitude at P | Targeted amplitude at 2P |
|---|---:|---:|---|---|---:|---:|
| ATLAS `o` | 0.798447 | -27.802 | none | 0.798446 d, -36.915 | 0.0330 mag | 0.0373 mag |
| ATLAS `c` | 0.234820 | -5.669 | none | 0.209311 d, -4.836 | 0.0542 mag | 0.0792 mag |
| Combined, demeaned `c+o` | 0.798447 | -28.282 | none | — | — | — |

The frozen `periods2` algorithm masks its predeclared daily and lunar alias frequencies. Neither band satisfies the required blind-period match, despite strong overall periodic power at other periods. The ATLAS phase plot includes reported measurement uncertainties at P and 2P.

## Source attribution and state

The target has ZTF median `r = 17.473` and `g = 19.031`; the ATLAS median `o` is 17.019 with median 5-sigma depth 18.98. Gaia DR3 reports RUWE 0.963. No Gaia neighbour is listed within 5 arcsec; the nearest is 5.700 arcsec away at `G = 20.651`, 3.59 mag fainter. This does not rule out low-level blending in ATLAS's broader aperture. The data are deep enough to detect individual measurements, but the measured modulation and band-specific cadence do not produce the plan's independent blind recovery. The existing unresolved state is retained.

The originating p135 catalogue checks reported `not_found_in_searched_catalogues`; a VSX result 55.059 arcsec away was not positionally associated with this target. External registration remains unconfirmed. No formal discovery claim is made.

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
  uv run python studies/2026-12-04-ztfdr-488212100018457-atlas-validation/reproduce.py
uv run ultra candidates studies/2026-12-04-ztfdr-488212100018457-atlas-validation/candidates.json
```
