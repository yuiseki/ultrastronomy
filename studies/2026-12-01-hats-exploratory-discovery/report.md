# Exploratory Discovery Report: ZTF DR24 HATS Patch (`ra=244.26606, dec=+0.70083`, r=0.15 deg)

## Computed

- **Mode**: Exploratory Discovery (`exploratory: true`, [plan.md](plan.md)).
- **Data**: Local MD5-verified ZTF DR24 HATS lightcurve partition `Norder=5/Dir=0/Npix=7831` (DOI `10.26131/IRSA598`, `hmjd < 61041.0`, `catflags & 32768 == 0`, **0 IRSA API requests**) + AAVSO VSX (`oid <= 10800000`, 1 request, 9 entries within 0.20 deg).
- **Sample**: 931 r-band stars with $\ge 100$ epochs retrieved offline in **1.43 s**; **346** eligible uncatalogued stars ($13.5 \le r_{\text{med}} \le 19.0$, $\ge 100$ epochs, $> 5''$ from VSX).
- **Search**: `periods2.best_periods` at Bonferroni-adjusted threshold $10^{-8}$ ($5 + \lceil \log_{10} 346 \rceil$). Compute time: 1327.93 s (0.26 stars/s, single-threaded).
- **Outcome**: **9 flagged**, **8 automatically rejected** (`alias_or_schedule`: 8), **1 surviving candidate** moved to `unresolved` after offline g-band match and catalogue checks (`uv run ultra candidates` passes: `ok`).

| Object ID | RA (deg) | Dec (deg) | r_med | n_r | r Period (d) | r log10 FAP | g-band (n, P, log10 FAP) | Catalogues (VSX 30", Chen+2020 5", GaiaVar 5") | Final State |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| `ZTFDR-430213200005392` | 244.123474 | +0.674405 | 16.821 | 560 | 0.634616 | -47.226 | `430113200003532` (332, 0.634615 d, -14.282, exact) | 0, 0, 0 | `unresolved` |
| 6 stars (`430213200003248` etc.) | — | — | 13.6–15.1 | 560 | 0.49035–0.49038 | -8.27 to -9.55 | not queried | — | `rejected` (`alias_or_schedule`) |
| `ZTFDR-430213200003504` | 244.214142 | +0.818623 | 14.056 | 560 | 0.249328 | -9.225 | not queried | — | `rejected` (`alias_or_schedule`) |
| `ZTFDR-430213200006588` | 244.229019 | +0.585101 | 15.545 | 560 | 0.199566 | -14.231 | not queried | — | `rejected` (`alias_or_schedule`) |

Evidence files: [discovery_summary.json](evidence/discovery_summary.json), [candidates.json](candidates.json).

## Inferred

1. **The 2% alias filter cleanly separated schedule harmonics from a non-alias periodic signal**: All 8 rejected stars sat at known sidereal/lunar sidebands (`0.49035 d` $\approx 1/(2 + f_{\text{moon}})$, `0.24933 d` $\approx 1/(4 f_{\text{sid}})$, `0.19957 d` $\approx 1/(5 f_{\text{sid}})$) that leaked just outside version 2's fixed `±0.01 c/d` / `±0.005 c/d` mask.
2. **One strong two-band periodic candidate (`ZTFDR-430213200005392`) warrants independent-survey follow-up**: It shows the same non-alias period (`0.634616 d` in r, `0.634615 d` in g) in two ZTF bands with strong significance (`log10_fap = -47.2` and `-14.3`) at $r = 16.82$ (bright enough for ATLAS, ASAS-SN, and Gaia), and is absent from VSX (30"), Chen et al. (2020, 5"), and Gaia DR3 `vari_summary` (5").
3. **Remaining computational bottleneck**: Offline HATS retrieval took only 1.43 s for 931 stars, whereas single-threaded `periods2.best_periods` took 1327.93 s for 346 stars (3.8 s/star at 560 epochs). Parallelizing or vectorizing Lomb-Scargle across stars is now the primary compute bottleneck.

## Not verified

- **Independent non-ZTF survey photometry for `ZTFDR-430213200005392`**: ZTF g-band uses the same telescope as r-band; non-ZTF data (e.g. ATLAS, ASAS-SN, Gaia epoch photometry) has not yet been checked, so the object remains `unresolved` and is not `independently_supported` or confirmed.
- **Visual inspection of phase-folded light curves and image cutouts**: Not performed; crowding/blending below 5" or outside ZTF DR24 r-band is not visually ruled out.
- **SIMBAD / ATLAS / ASAS-SN variable catalogues**: Only VSX (30"), Chen et al. (2020, 5"), and Gaia DR3 `vari_summary` (5") were queried.
- **True constancy of the 8 rejected stars**: Rejection as `alias_or_schedule` is an operational triage decision, not proof that those stars are non-variable.
