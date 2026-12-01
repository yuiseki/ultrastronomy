# Deep Novelty & Quality Validation: Gaia DR3 `4409339564973024000` (`ZTFDR-430212200004571`)

- **Date (UTC)**: `2026-12-01`
- **Origin Patch**: `studies/2026-12-01-hats-n5-7832-p011` (`hats-n5-7832-p011`, ZTF DR24 HATS `Norder=5/Dir=0/Npix=7832`)
- **Scientific State**: `unresolved` (awaiting independent ATLAS Forced Photometry validation)
- **Prior-Literature Status**: `not_found_in_searched_catalogues`
- **External Registration Status**: `not_registered_in_vsx_simbad`

## 1. Astrometry & Physical Properties

| Parameter | Value | Source |
|---|---|---|
| Gaia DR3 `source_id` | `4409339564973024000` | VizieR `I/355/gaiadr3` |
| ZTF DR24 OIDs | `430212200004571` (*r*), `430112200003160` (*g*) | Local ZTF DR24 HATS |
| Aliases | `TIC 188333282`, `2MASS J15533635-0114406`, `AllWISE J155336.33-011440.5`, `PSO J238.4014-01.2446` (`objID 106502384014096906`) | VizieR cross-match |
| ICRS (Epoch 2016.0) | `RA = 238.40140650 deg`, `Dec = -1.24458460 deg` | Gaia DR3 |
| J2000 (Propagated) | `15 53 36.364 -01 14 40.52` (`238.40151603, -1.2445891`) | Proper-motion propagated (`0.3946"` shift) |
| Proper Motion | `pmRA = -24.639 mas/yr`, `pmDE = +1.012 mas/yr` | Gaia DR3 |
| Parallax / Distance | `Plx = 6.6460 +/- 0.0626 mas` (S/N `106.2`), `rgeo = 149.5 pc` (`147.9–150.9 pc`) | Gaia DR3 / `I/352/gedr3dis` |
| Photometry & Params | `G = 16.685`, `BP-RP = 3.000`, `Teff = 3374 K` (TIC `3180 K`, `R = 0.335 R_sun`, `M = 0.317 M_sun`), `logg = 4.84`, `RUWE = 0.907` | Gaia DR3 / TIC v8.2 |
| Isolation | Nearest Gaia DR3 source within `30"` is at `15.96"` (`G = 20.93`, `4.25 mag` fainter) | Gaia DR3 & Legacy DR10 / PS1 cutouts |

## 2. ZTF DR24 (`catflags == 0`) Photometric Validation

- **ZTF *r*** (`n = 473`, `HMJD < 61041.0`): Blind `periods2` recovers `P = 43.620473 d` with `log10(FAP) = -11.375`, 2-harmonic range `17.233–17.271 mag` (`ptp_amp = 0.0377 mag`, `Epoch_min = HJD 2459723.29132`).
- **ZTF *g*** (`n = 329`, `HMJD < 61041.0`): Blind `periods2` independently peaks at `P = 43.522215 d` (within `0.23%` of *r*), with an in-phase 2-harmonic modulation of larger amplitude (`0.0661 mag`, `18.790–18.856 mag`), physically consistent with cool starspot rotational modulation on an M3–M4 dwarf. Isolated bright *g*-band excursions (`~0.3–0.5 mag` above quiescent level) are also visible and consistent with chromospheric activity on a nearby mid-M dwarf.
- **Seasonal Stability (2018–2025, 8 seasons)**: Peak-to-peak amplitude persists across all 8 observing seasons (`0.0286–0.0594 mag`) with mild phase drift (`-0.18` to `+0.13` cycles) and slow mean-brightness modulation (`~0.04 mag`), classic signatures of evolving starspots (`BY` / `ROT` type).
- **Comparison Stars (5 same-field ZTF *r* stars, `r = 17.11–17.59`, `n = 405–475`, `92"–211"` away)**: All non-variable (`blind log10(FAP) > -1.10`), with maximum forced 2-harmonic amplitude at `P = 43.620473 d` of `0.0106 mag` (median `0.0041 mag`, ~9x smaller than the target).

## 3. Prior-Literature & Catalogue Screening

- **Unrestricted Live AAVSO VSX** (`2026-12-01T14:33Z`): `0` matches within `60"`; nearest VSX entries in `180"`/`360"` are unrelated stars; `0` hits across all 6 identifiers.
- **SIMBAD CfA TAP** (`2026-12-01T14:33Z`): `0` matches within `15"` and `60"`, and `0` identifier hits.
- **Targeted VizieR Variability Catalogues** (recorded in `p011` + re-verified): `0` matches in `B/vsx/vsx`, `B/gcvs/gcvs_cat`, `J/ApJS/249/18/table2` (Chen+ 2020), `J/AJ/156/241/table4`, `II/366/catv2021` (ASAS-SN), `I/358/varisum`, `I/358/vrmod` (Gaia DR3 Variability), `J/AJ/164/251/table1`.
- **Arévalo et al. (2026, `J/A+A/705/A247/catalog`)**: Two entries present, both explicitly classified as `nonvar-star` (`predVarClass = None`), i.e., **not** a prior variability report.
- **Literature APIs & Web Search**: `0` hits in arXiv (all 5 identifiers), `0` hits in OpenAlex (4 succeeded; `430212200004571` returned HTTP error), `0` hits in web search for Gaia ID, ZTF OID, TIC, 2MASS, and AllWISE names. NASA ADS API returned `401` (unauthenticated, recorded as not verified). VizieR 5" all-catalogue VOTable timed out under CfA mirror load (recorded as not verified).

## 4. Archival Plots & Reproducibility

- Script: `reproduce.py`
- Structured evidence: `evidence/novelty-validation.json`
- Plots: `plots/phase-folded-ztf-rg.png`, `plots/seasonal-stability.png`, `plots/finding-chart-archival.png`
