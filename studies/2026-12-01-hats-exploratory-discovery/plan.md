# Exploratory Discovery Study: ZTF DR24 HATS Patch (`ra=244.26606, dec=0.70083`, r=0.15 deg)

- **Date**: 2026-12-01
- **Mode**: **Exploratory Discovery** (`exploratory: true`, per `docs/discovery.md`).
- **Data source**: Local MD5-verified ZTF DR24 HATS snapshot (`DOI: 10.26131/IRSA598`, `Norder=5/Dir=0/Npix=7831`, `hmjd < 61041.0`, `catflags & 32768 == 0`, zero IRSA API requests) + AAVSO VSX (`oid <= 10800000`, 1 request).

## Pre-search selection & threshold

1. **Sample**: All ZTF DR24 r-band (`filterid = 2`) stars within 0.15 deg of `(244.26606, +0.70083)` with median magnitude `13.5 <= r_med <= 19.0`, `n_points >= 100`, and no VSX entry (`oid <= 10800000`) within 5 arcseconds.
2. **Search**: `periods2.best_periods` unchanged on `hmjd` light curves.
3. **Threshold (Bonferroni / look-elsewhere adjusted)**: Flag when `log10_fap < -(5 + ceil(log10(max(N, 1))))` for $N$ searched stars.
4. **Pre-registered automatic rejections** (`mission_discovery` rules):
   - `insufficient_data`: `n_points < 100`
   - `alias_or_schedule`: `mission_discovery.near_alias_2pct(period)`
   - `catalogued`: VSX entry within 30 arcseconds
   - `neighbour_or_blend`: brighter ZTF DR24 source within 5 arcseconds
5. **Immediate offline follow-up for surviving `candidate` objects**:
   - Check ZTF DR24 g-band (`filterid = 1`) from the **same local HATS partition** (zero network requests) with `periods2.best_periods`.
   - Cross-match against Chen et al. (2020, VizieR `J/ApJS/249/18/table2`, 5 arcsec) and Gaia DR3 variability (`I/358/varisum`, 5 arcsec) via VizieR CfA mirror (`resilience.with_mirrors`).
   - Record all flagged objects (including rejections) in `candidates.json` and validate with `uv run ultra candidates`.
