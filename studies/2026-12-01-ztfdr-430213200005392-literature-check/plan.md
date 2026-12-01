# Study Plan: Pre-VSX Literature and Existing-Catalogue Check for Gaia DR3 4408556953212027520 (`ZTFDR-430213200005392`)

## Goal
Before considering any external submission (such as AAVSO VSX), perform a final, unrestricted search of existing variable-star catalogues, astronomical databases, and published literature for **Gaia DR3 `4408556953212027520`** (`ZTFDR-430213200005392`), accounting for Gaia `source_id`, cross-matched aliases, celestial coordinates, and proper motion.

This study explicitly distinguishes between:
- **Not registered / not listed** in the queried catalogues at the recorded UTC timestamp, and
- **Unreported / novel** in the entire astronomical literature (which cannot be asserted solely from automated catalogue queries).

## Target Astrometry and Proper-Motion Propagation
From `studies/2026-12-01-ztfdr-430213200005392-gaia-id`:
- Gaia DR3 `source_id`: `4408556953212027520`
- ICRS Epoch 2016.0: `RA = 244.12348458 deg`, `Dec = +0.67438674 deg`
- Proper motion: `pmRA = -8.706 mas/yr`, `pmDE = -5.671 mas/yr` (`|pm| ≈ 10.39 mas/yr`)
- Linear propagation to representative survey epochs:
  - J2000.0 (2000.0, $\Delta t = -16.0\text{ yr}$): `RA = 244.12352328 deg` (`16h 16m 29.646s`), `Dec = +0.67441194 deg` (`+00d 40m 27.88s`), total shift `0.166"`
  - 2MASS (~2000.0): same as J2000.0
  - WISE/AllWISE (~2010.5): shift `0.057"` from 2016.0
  - PS1 (~2012.0): shift `0.042"` from 2016.0
  - ZTF/ATLAS (~2021.0–2026.0): shift `0.05"`–`0.10"` from 2016.0

Because the 26-year proper motion is only ~0.27", a 5" match radius easily encompasses all survey epochs while remaining well below the 17.6" separation to the nearest Gaia DR3 neighbour. We additionally query 15" and 60" radii in variable-star and bibliographic databases to detect any blended or poorly localized historical entries.

## Planned Checks
1. **Unrestricted live AAVSO VSX search**:
   - Cone search via `https://vsx.aavso.org/index.php?view=api.list` at J2000 coordinates with radius `60"` (`0.016667 deg`) and **no `max_oid` cutoff**.
   - Direct identifier lookup via `view=api.object` for `Gaia DR3 4408556953212027520` and cross-matched aliases (e.g., 2MASS, AllWISE).
2. **SIMBAD search**:
   - TAP query (`simbad.cds.unistra.fr` / fallback mirrors) by identifier (`Gaia DR3 4408556953212027520` and discovered aliases) and by cone (`15"` and `60"`).
3. **Cross-ID enumeration via VizieR**:
   - Query `I/355/gaiadr3`, `I/345/gaia2`, `II/246/out` (2MASS), `II/328/allwise` (AllWISE), `II/363/unwise` (unWISE), `II/349/ps1` (PS1 DR1), `V/154/sdss16` (SDSS DR16), `I/353/gsc242` (GSC 2.4.2), and `I/322A/out` (UCAC4) at epoch-appropriate coordinates within `5"`.
   - Confirm whether Gaia DR2 had the same or a different `source_id`.
4. **Broad VizieR catalogue & variability search**:
   - Perform an **unrestricted VizieR catalogue inventory** within `5"` of the target position (listing every VizieR table that contains a row within 5" of the target) so that unexpected rotation-period or variability tables are not missed.
   - Explicitly query key variability/rotation catalogues within `15"`–`60"`:
     - `B/vsx/vsx` (VSX mirror, 60")
     - `B/gcvs/gcvs_cat` (GCVS v5.1, 60")
     - `J/ApJS/249/18/table2` & `table3` (Chen et al. 2020 ZTF periodic & suspected variables, 15")
     - `J/AJ/156/241/table4` (Heinze et al. 2018 ATLAS variable stars, 15")
     - `II/366/catv2021` (ASAS-SN Variable Stars v2.1, 30")
     - `I/358/varisum`, `I/358/vclassre`, `I/358/vrmod`, `I/358/veb` (Gaia DR3 variability, rotation modulation, eclipsing binaries, 15")
     - `J/AJ/164/251` (Lu et al. 2022 ZTF rotation periods, 15")
     - `J/ApJS/249/22` / `J/A+A/635/A43` / other M-dwarf / ZTF rotation tables if present in VizieR
5. **NASA ADS and public literature search**:
   - Test NASA ADS API endpoint (`https://api.adsabs.harvard.edu/v1/search/query`) without private credentials; record HTTP status honestly if a personal API token is required.
   - Perform structured web/literature searches for the Gaia DR3/DR2 `source_id`, 2MASS ID, AllWISE ID, PS1 `objID`, ZTF OIDs, and J2000 coordinates, recording exact query strings, timestamps, and outcomes.

## Candidate State Policy
- If a prior variability report / period / classification is found, document it and update the candidate state accordingly (e.g., `rejected` as already catalogued, or keep under review if ambiguous).
- If no prior variability report is found in the searched resources, **retain** the current state (`independently_supported`); do **not** promote to `externally_confirmed` and do **not** submit to VSX.

## Outputs
- `studies/2026-12-01-ztfdr-430213200005392-literature-check/reproduce.py`
- `studies/2026-12-01-ztfdr-430213200005392-literature-check/evidence/` (JSON evidence files with timestamps, URLs, radii, raw results, and errors)
- `studies/2026-12-01-ztfdr-430213200005392-literature-check/candidates.json`
- `studies/2026-12-01-ztfdr-430213200005392-literature-check/report.md`
