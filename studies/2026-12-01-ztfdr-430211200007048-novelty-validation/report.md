# Deep Novelty & Quality Validation: Gaia DR3 `4409202744493607168` (`ZTFDR-430211200007048`)

- **Date (UTC)**: `2026-12-01`
- **Origin Patch**: `studies/2026-12-01-hats-n5-7832-p013` (`hats-n5-7832-p013`, ZTF DR24 HATS `Norder=5/Dir=0/Npix=7832`)
- **Scientific State**: `unresolved` (awaiting independent ATLAS Forced Photometry validation)
- **Prior-Literature Status**: `not_found_in_searched_catalogues`
- **External Registration Status**: `not_registered_in_vsx_simbad`

## 1. Astrometry & Physical Properties

| Parameter | Value | Source |
|---|---|---|
| Gaia DR3 `source_id` | `4409202744493607168` | VizieR `I/355/gaiadr3` |
| ZTF DR24 OIDs | `430211200007048` (*r*), `430111200004557` (*g*) | Local ZTF DR24 HATS |
| Aliases | `TIC 168535218`, `2MASS J16010090-0121437`, `AllWISE J160100.92-012143.7`, `PSO J240.2538-01.3621` (`objID 106362402537615876`) | VizieR cross-match |
| ICRS (Epoch 2016.0) | `RA = 240.25375483 deg`, `Dec = -1.36211883 deg` | Gaia DR3 |
| J2000 (Propagated) | `16 01 00.910 -01 21 43.68` (`240.25379219, -1.36213421`) | Proper-motion propagated (`0.145"` shift) |
| Proper Motion | `pmRA = -8.404 mas/yr`, `pmDE = +3.460 mas/yr` | Gaia DR3 |
| Parallax / Distance | `Plx = 4.2269 +/- 0.0546 mas` (S/N `77.4`), `rgeo = 234.3 pc` | Gaia DR3 / `I/352/gedr3dis` |
| Photometry & Params | `G = 16.446`, `BP-RP = 2.580`, `Teff = 3607 K`, `RUWE = 1.012`, `Tmag = 15.239` | Gaia DR3 / TIC v8.2 |
| Neighbour / Blend Check | Nearest Gaia DR3 source is `4409202744493606528` at `6.26"` (`G = 17.23`, `r = 17.14`, `g = 18.04`). Direct ZTF `catflags == 0` inspection of this neighbour (`ZTFDR-430211200007053` / `430111200004560`, `n = 514` / `338`) confirms it is completely non-variable (`log10(FAP) = 0.000` in *r*, `-0.038` in *g*), ruling out neighbour contamination in ZTF PSF photometry (`2"`). Note: in wider ATLAS apertures (`~7"`), this steady neighbour can dilute observed amplitude. | Local ZTF HATS & Gaia DR3 / PS1 cutout |

## 2. ZTF DR24 (`catflags == 0`) Photometric Validation

- **ZTF *r*** (`n = 515`, `HMJD < 61041.0`): Blind `periods2` recovers `P = 2.679229 d` with `log10(FAP) = -16.900`, 2-harmonic range `16.708–16.740 mag` (`ptp_amp = 0.0322 mag`, `Epoch_min = HJD 2459753.03872`).
- **ZTF *g*** (`n = 336`, `HMJD < 61041.0`): Forced 2-harmonic folding at `P = 2.679229 d` recovers an in-phase modulation with larger amplitude (`0.0418 mag`, `18.317–18.359 mag`), consistent with cool starspot rotational modulation on a rapidly rotating M1–M2 dwarf (`BY` / `ROT`).
- **Seasonal Stability (2018–2025, 8 seasons)**: Modulation persists across 8 seasons with active-cycle amplitude variation (`0.0205–0.0675 mag`, peaking in 2019 and 2022–2023) and coherent phase during high-amplitude seasons (`-0.04` to `+0.05` cycles).
- **Comparison Stars (5 same-field ZTF *r* stars, `r = 16.2–17.3`, `30" < sep < 5'`)**: All non-variable, with maximum forced 2-harmonic amplitude at `P = 2.679229 d` of `0.0062 mag` (~5x smaller than the target).

## 3. Prior-Literature & Catalogue Screening

- **Unrestricted Live AAVSO VSX** (`2026-12-01T14:49Z`): `0` matches within `60"`; `0` hits across all 6 identifiers.
- **SIMBAD CfA TAP** (`2026-12-01T14:49Z`): `0` matches within `15"` and `60"`, and `0` identifier hits.
- **Targeted VizieR Variability Catalogues**: `0` matches across all 11 targeted catalogues including `B/vsx/vsx`, `B/gcvs/gcvs_cat`, `J/ApJS/249/18/table2`, `J/AJ/156/241/table4`, `II/366/catv2021`, `I/358/varisum`, `I/358/vrmod`, `J/AJ/164/251/table1`, and **absent (`0` rows) from Arévalo et al. (2026, `J/A+A/705/A247/catalog`)**.
- **Literature APIs & Web Search**: `0` hits in arXiv, OpenAlex, and web search across Gaia ID, ZTF OID, TIC, 2MASS, and AllWISE identifiers. NASA ADS API returned `401` (unauthenticated, recorded as not verified). VizieR 5" all-catalogue VOTable timed out under CfA mirror load (recorded as not verified).

## 4. Archival Plots & Reproducibility

- Script: `reproduce.py`
- Structured evidence: `evidence/novelty-validation.json`
- Plots: `plots/phase-folded-ztf-rg.png`, `plots/seasonal-stability.png`, `plots/finding-chart-archival.png`
