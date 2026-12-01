# Exploratory Validation Study: Ten Uncatalogued Stars Flagged by `ztf-known-periods` (v1)

## Computed

All ten uncatalogued stars flagged at $\text{FAP} < 10^{-3}$ across the four verified `ztf-known-periods` (v1) records (`2026-11-23-qoder`, `2026-12-01-claude`, `2026-12-01-opencode-v1`) were evaluated according to [plan.md](plan.md). All ten ended `rejected` (0 `candidate`, 0 `unresolved`, 0 `independently_supported`), validated by `uv run ultra candidates studies/2026-12-01-flagged-v1/candidates.json` (`ok`).

| Object ID | Origin | r_med (mag) | v1 Period (d) | v2 Period (d) | v2 log10 FAP | Brighter ZTF <=5" | g-band (n, v2 log10 FAP) | Final State (Reason) |
|---|---|---:|---:|---:|---:|---|---|---|
| `ZTFDR-822206100012290` | `2026-12-01-opencode-v1` | 21.13 | 29.467468 | 0.329022 | -2.458 | no | not queried | `rejected` (`alias_or_schedule`) |
| `ZTFDR-736206400014262` | `2026-12-01-claude` | 20.69 | 29.560691 | 0.243804 | -2.689 | no | not queried | `rejected` (`alias_or_schedule`) |
| `ZTFDR-530201300009245` | `2026-12-01-claude` | 19.99 | 0.994551 | 0.199567 | -1.863 | no | not queried | `rejected` (`alias_or_schedule`) |
| `ZTFDR-758211200001071` | `2026-12-01-opencode-v1` | 21.12 | 1.035005 | 22.116824 | -2.839 | no | not queried | `rejected` (`alias_or_schedule`) |
| `ZTFDR-736206400040315` | `2026-12-01-claude` | 20.31 | 0.994669 | 0.199560 | -9.786 | no | timed out (2x) | `rejected` (`alias_or_schedule`) |
| `ZTFDR-797216300000746` | `2026-11-23-qoder` | 21.06 | 29.537164 | 0.336520 | -5.699 | no | 256, -0.375 | `rejected` (`not_reproduced`) |
| `ZTFDR-530201300009293` | `2026-12-01-claude` | 20.51 | 0.332413 | 0.199560 | -5.036 | no | 130, -0.031 | `rejected` (`not_reproduced`) |
| `ZTFDR-796213300010174` | `2026-11-23-qoder` | 21.13 | 1.034975 | 0.336517 | -3.985 | yes (0.46", `797216300000746`) | not queried | `rejected` (`neighbour_or_blend`) |
| `ZTFDR-382206400136116` | `2026-12-01-claude` | 19.85 | 0.994531 | 0.249316 | -3.022 | yes (4.09", r=18.66) | not queried | `rejected` (`neighbour_or_blend`) |
| `ZTFDR-382206400157832` | `2026-12-01-claude` | 20.38 | 0.368914 | 0.368914 | -3.276 | yes (2.92", r=20.21) | 2, None | `rejected` (`neighbour_or_blend`) |

- **Catalogue cross-matches (Check 2, 6 Check-1 survivors)**: VSX within 30 arcseconds returned 0 matches for all 6; Chen et al. (2020, VizieR `J/ApJS/249/18/table2`) within 5 arcseconds returned 0 matches for all 6; Gaia DR3 variability summary (`I/358/varisum`, 5 arcseconds) returned 0 matches for all 6; Gaia DR3 main (`I/355/gaiadr3`, 3 arcseconds) returned 0 matches for 5 of 6 and 2 faint sources (`G = 20.63`, `VarFlag = NOT_AVAILABLE`) for `ZTFDR-382206400136116`; Pan-STARRS1 (`II/349/ps1`, 3 arcseconds) returned 0 matches for all 6.
- **Evidence files**: [check1_alias_v2.json](evidence/check1_alias_v2.json), [check2_catalogues.json](evidence/check2_catalogues.json), [check2_gaia_ps1.json](evidence/check2_gaia_ps1.json), [check3_gband.json](evidence/check3_gband.json), [candidates.json](candidates.json).

## Inferred

1. **All ten v1 flags are faint stars ($r \approx 19.85\text{–}21.13$)**: Because `ztf-known-periods` (v1/v2) applies the 13.5–19.0 magnitude range only to known VSX variables and not to the `not catalogued` background group, every flagged uncatalogued star in the verified v1 records sits near ZTF's faint detection limit, where moonlight and sky background modulate photometry strongly. This supports restricting the discovery mission `ztf-uncatalogued-periods` to $13.5 \le r \le 19.0$.
2. **High-order sidereal harmonics leak just outside version 2's fixed `±0.01 c/d` mask**: Five of the six stars that remained below $10^{-3}$ under `periods2` shifted to high-order daily/lunar harmonics whose offset from an integer scales with harmonic order $n$: $4 f_{\text{sid}} = 4.01095\text{ c/d}$ (`ZTFDR-382206400136116`) and $5 f_{\text{sid}} \approx 5.011\text{ c/d}$ (`ZTFDR-736206400040315`, `ZTFDR-530201300009293`), just beyond the fixed `±0.01 c/d` half-width, as well as $3 - f_{\text{moon}} \approx 2.9716\text{ c/d}$ (`ZTFDR-797216300000746`, `ZTFDR-796213300010174`). In the two cases with well-sampled ZTF g-band curves (130 and 256 epochs), neither signal reproduced at all (`log10_fap = -0.031` and `-0.375`).
3. **Same physical star in adjacent ZTF fields**: `ZTFDR-797216300000746` and `ZTFDR-796213300010174` lie 0.46 arcseconds apart at $r \approx 21.1$ and both shifted to the identical v2 period (`0.33652 d`).
4. **The lone non-alias star (`ZTFDR-382206400157832`) is blended and faint**: It sits in a crowded field with a brighter ZTF neighbour 2.92 arcseconds away (`ZTFDR-382206400156380`, $r = 20.21$, 389 epochs) and has only 2 ZTF g-band detections.

## Not verified

- **IRSA ZTF g-band for `ZTFDR-736206400040315`**: Both query attempts timed out after 45–60 s (`evidence/check3_gband.json`). Its rejection rests on the computed r-band v1 (0.994669 d) and v2 (0.199560 d = 5.0110 c/d) schedule aliases, not on g-band non-reproduction.
- **ESA Gaia TAP direct queries**: `gea.esac.esa.int/tap-server/tap/sync` returned an HTML maintenance/DR1 page during this session; Gaia DR3 checks were instead performed through the VizieR CfA mirror (`vizier.cfa.harvard.edu/viz-bin/asu-tsv`), which does not serve raw Gaia epoch photometry.
- **Non-ZTF epoch photometry**: Because all ten stars are at $r \approx 19.85\text{–}21.13$ (undetected in Gaia DR3 for 5 of 6 Check-1 survivors and in PS1 DR1 for all 6), no non-ZTF light curves were obtained.
- **Visual inspection of phase-folded curves and cutout images**: Not performed; no image cutouts were fetched.
- **Exploratory status**: All ten stars were selected after seeing their v1 periods in `contributions/`. Nothing in this study modifies `periods2.py` or any record in `contributions/`.
