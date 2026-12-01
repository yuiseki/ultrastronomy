# Exploratory Discovery Plan: Patch `hats-n5-7831-p002`

- **Date**: `2026-12-01`
- **Mode**: **Exploratory Discovery** (`exploratory: true`, per `docs/discovery.md` and `.agents/skills/ultra-autonomous-discovery/SKILL.md`)
- **Patch ID**: `hats-n5-7831-p002`
- **Data Source**: Already-downloaded local ZTF DR24 HATS Parquet (`Norder=5/Dir=0/Npix=7831/part0.snappy.parquet`, `DOI: 10.26131/IRSA598`, zero data download)
- **Sky Cone**: `RA = 244.800 deg`, `Dec = +1.200 deg`, `radius = 0.20 deg` (verified non-overlapping with `hats-n5-7831-p001` at `244.26606, +0.70083, r=0.15 deg`; separation `0.731 deg > 0.35 deg`)

## Pre-Registered Selection & Thresholds

1. **Sample**: All ZTF DR24 `r`-band (`filterid = 2`) sources inside the cone with strict **`catflags == 0`**, `hmjd < 61041.0`, `n_points >= 100`, and `13.5 <= r_med <= 19.0`.
2. **Algorithm**: Frozen `periods2.best_periods` (parallelized across 4 CPU workers with checkpointing; identical numerical output to serial execution).
3. **Thresholds**:
   - **Patch-level Bonferroni**: `log10_fap < -(5 + ceil(log10(max(N_patch, 1))))`
   - **Cumulative Bonferroni** (including `346` stars from `hats-n5-7831-p001`): `log10_fap < -(5 + ceil(log10(max(346 + N_patch, 1))))`
   - Stars passing the patch-level threshold are flagged (`flagged`) and evaluated against both thresholds.
4. **Cheap Local Triage (zero network calls first)**:
   - `alias_or_schedule`: `mission_discovery.near_alias_2pct(period)` -> `rejected`
   - `neighbour_or_blend`: brighter ZTF DR24 source within `5"` in the same Parquet partition -> `rejected`
   - Local ZTF `g`-band (`catflags == 0`, within `5"`) check via `periods2.best_periods`: check consistency with `P`, `P/2`, or `2P` within 1%.
5. **External Catalogue, Prior-Literature & Physical Validation (for cheap-triage survivors)**:
   - Unrestricted live AAVSO VSX (`60"`, no `max_oid`), SIMBAD CfA TAP (`15"`), VizieR targeted variability tables (`B/vsx/vsx`, `B/gcvs/gcvs_cat`, Chen+ 2020, Heinze+ 2018, ASAS-SN v2.1, Gaia DR3 `varisum`/`vrmod`, Lu+ 2022, Arévalo+ 2026), and unrestricted VizieR `5"` all-catalogue inventory.
   - Gaia DR3 identification (`I/355/gaiadr3`, `I/352/gedr3dis`, `IV/39/tic82`, `II/246/out`, `II/328/allwise`, `30"` Gaia neighbours).
   - Anonymous independent photometry check (Pan-STARRS1 DR2 MAST epoch photometry).
   - Known catalogued variable stars with published periods -> `rejected` (`catalogued`).
   - Strong uncatalogued (or unperiodized-only) `unresolved` candidates suitable for ATLAS Forced Photometry -> appended to `HUMAN_QUEUE.md` without blocking.
