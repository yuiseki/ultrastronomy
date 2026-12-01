# Pre-VSX Literature and Existing-Catalogue Check: Gaia DR3 `4408556953212027520` (`ZTFDR-430213200005392`)

- **Study ID**: `2026-12-01-ztfdr-430213200005392-literature-check`
- **Target**: Gaia DR3 `4408556953212027520` / `ZTFDR-430213200005392`
- **Verification UTC Window**: `2026-12-01T10:50:33Z` – `2026-12-01T10:52:41Z`
- **Candidate State**: `independently_supported` (retained; no external submission performed)
- **Reproduction Script**: [reproduce.py](reproduce.py)

---

## Executive Summary

1. **Not registered in VSX, SIMBAD, or major dedicated variable-star catalogues (as of 2026-12-01 UTC)**:
   - Unrestricted live **AAVSO VSX** queries (no `max_oid` cutoff; 60" and 180" cones plus 8 cross-matched aliases) returned **0 matches** (a 360" sanity check returned the nearest unrelated VSX star at ~321", confirming API functionality).
   - **SIMBAD** (via CfA TAP mirror; 15" and 60" cones plus 8 aliases) returned **0 matches**.
   - Eleven targeted variability/rotation catalogues in **VizieR** (`B/vsx/vsx`, `B/gcvs/gcvs_cat`, Chen+ 2020 ZTF `table2`/`table3`, Heinze+ 2018 ATLAS, ASAS-SN v2.1, Gaia DR3 `varisum`/`vclassre`/`vrmod`/`veb`, Lu+ 2022 ZTF rotation) returned **0 matches**.
2. **Prior automated variability classification FOUND in VizieR (2026)**:
   - An unrestricted **VizieR all-catalogue inventory** (all 40 tables containing a row within 5") uncovered a match in **`J/A+A/705/A247/catalog`** (**Arévalo et al. 2026**, *A&A* 705, A247; `arXiv:2510.06898`, *"Unlocking AGN Variability with Custom ZTF Photometry for High-Fidelity Light Curves and Robust Selection"*).
   - Entry `OID = 1424_000430_zg_c13_q2` (0.162" from J2000 target position, ZTF *g*-band, 104 epochs over 1559.82 d) reports **`Pvar = 1.000`**, **`predInitClass = variable` (0.637)**, **`predVarClass = Periodic` (0.613)**, **`predClass = Periodic-other` (0.737)**, and `CleanAgnCand = 0`.
   - **No period value, physical variability subtype (e.g., ROT/BY), ZTF *r*-band seasonal analysis, or independent ATLAS confirmation** is published in `J/A+A/705/A247/catalog`.
3. **Additional prior astrophysical context found in VizieR**:
   - Catalogued as the primary component of a **Gaia EDR3 wide binary candidate** in **El-Badry et al. (2021, MNRAS 506, 2269; `J/MNRAS/506/2269/catalog`)** and **Hwang et al. (2022, MNRAS 512, 3383; `J/MNRAS/512/3383/table2`)** with companion `Gaia DR3 4408556884492545408` (projected separation `23,690 AU`, `BinType = MSMS`, `R_chance_align = 0.0402`).
   - Stellar parameters from Gaia XP spectra in **Huson et al. (2025, ApJ 984, 58)** (`Teff ≈ 3656 K`, `log g = 4.60`, `[Fe/H] = -0.12`) and **Turchi et al. (2025, A&A 700, A195)** (`Teff = 3914 ± 59 K`, `log g = 4.62`) agree with our early-M / late-K dwarf identification.
4. **Distinction between "not registered" and "unreported"**:
   - This object is **not registered in AAVSO VSX or SIMBAD**, **but it is NOT unreported as a periodic variable** because Arévalo et al. (2026) already published an automated ZTF *g*-band `Periodic-other` classification (`Pvar = 1.000`). Furthermore, authenticated NASA ADS API full-text search was unavailable (HTTP 401 without personal token). **Novelty is therefore not asserted.**

---

## 1. Computed Evidence

### 1.1 Astrometry, Proper Motion, and Survey-Epoch Coordinates

From Gaia DR3 `I/355/gaiadr3` (Epoch 2016.0: `RA = 244.12348458 deg`, `Dec = +0.67438674 deg`, `pmRA = -8.706 mas/yr`, `pmDE = -5.671 mas/yr`, total proper motion `10.39 mas/yr`), linear propagation gives:

| Epoch label | Epoch (yr) | RA (deg) | Dec (deg) | Sexagesimal (ICRS) | Shift from 2016.0 (") |
|---|---:|---:|---:|---|---:|
| J2000 / 2MASS / SDSS | 2000.0 | 244.12352328 | +0.67441194 | `16 16 29.646 +00 40 27.88` | 0.1662 |
| AllWISE | 2010.5 | 244.12349788 | +0.67439540 | `16 16 29.639 +00 40 27.82` | 0.0571 |
| Pan-STARRS1 | 2012.0 | 244.12349425 | +0.67439304 | `16 16 29.639 +00 40 27.81` | 0.0416 |
| Gaia DR3 | 2016.0 | 244.12348458 | +0.67438674 | `16 16 29.636 +00 40 27.79` | 0.0000 |
| ZTF mid-baseline | 2021.5 | 244.12347128 | +0.67437808 | `16 16 29.633 +00 40 27.76` | 0.0571 |
| Current | 2026.9 | 244.12345822 | +0.67436957 | `16 16 29.630 +00 40 27.73` | 0.1133 |

The total 26.9-year proper motion is `0.28"`, well inside our 5" cross-ID radius and far below the 17.6" separation to the nearest Gaia DR3 neighbour.

### 1.2 Cross-Matched Identifiers (Aliases)

All cross-IDs were retrieved via VizieR CfA mirror (`evidence/simbad-and-crossids.json`, radius 5" at survey-matched epoch):

| Survey / Catalogue | VizieR Table | Identifier / Alias | Separation (") | Key Photometry / Notes |
|---|---|---|---:|---|
| Gaia DR3 | `I/355/gaiadr3` | `Gaia DR3 4408556953212027520` | 0.000 | `G=16.652`, `BP-RP=2.209`, `RUWE=1.024`, `VarFlag=NOT_AVAILABLE` |
| Gaia DR2 | `IV/39/tic82` / `I/347/gaia2dis` | `Gaia DR2 4408556953212027520` | 0.000 | Identical `source_id` in DR2 and DR3 |
| TESS Input Catalog v8.2 | `IV/39/tic82` | `TIC 315624336` | 0.000 | Links 2MASS, AllWISE, Gaia DR2, SDSS |
| 2MASS PSC | `II/246/out` | `2MASS J16162963+0040278` | 0.115 | `J=14.152`, `H=13.396`, `K=13.245` |
| AllWISE | `II/328/allwise` | `AllWISE J161629.63+004027.8` | 0.103 | `W1=13.113`, `W2=13.080`, `var=00nn` |
| Pan-STARRS1 DR2 | `II/389/ps1_dr2` | `PSO 108802441234759712` | < 0.2 | Matches prior PS1 DR2 MAST `objID` |
| SDSS DR16 | `V/154/sdss16` | `SDSS 1237648675069100678` (primary; multiple run detections) | 0.008 | `g=18.395`, `r=16.965`, `i=16.044`, `z=15.495` |
| ZTF DR24 HATS | Local HATS | `ZTFDR-430213200005392` (*r*), `ZTFDR-430113200003532` (*g*) | — | From prior studies |
| Arévalo et al. (2026) | `J/A+A/705/A247/catalog` | `1424_000430_zg_c13_q2` | 0.162 | Custom ZTF *g*-band DI-Ap photometry |

### 1.3 Unrestricted Live AAVSO VSX Search

Evidence: [evidence/vsx-unrestricted.json](evidence/vsx-unrestricted.json) (checked `2026-12-01T10:50:48Z` – `10:50:53Z`, **no `max_oid` cutoff**):

| Query Type | Parameters | Matches | Result |
|---|---|---:|---|
| Cone search (60") | `ra=244.123523, dec=0.674412, radius=0.016667 deg` | **0** | `{"VSXObjects":[]}` |
| Cone search (180") | `ra=244.123523, dec=0.674412, radius=0.050000 deg` | **0** | `{"VSXObjects":[]}` |
| Cone search (360" sanity check) | `ra=244.123523, dec=0.674412, radius=0.100000 deg` | **1** | `Gaia DR3 4408556609614625792` (`OID=5828125`, `ROT`, ~321" away — unrelated star; confirms live API works) |
| Direct identifier lookup (`api.object`) | 8 aliases (`Gaia DR3/DR2`, `TIC`, `2MASS`, `AllWISE`, `PSO`, `SDSS`) | **0 / 8** | All returned empty `VSXObject` |

### 1.4 SIMBAD Search

Evidence: [evidence/simbad-and-crossids.json](evidence/simbad-and-crossids.json) (checked `2026-12-01T10:50:54Z` – `10:50:56Z` via `https://simbad.cfa.harvard.edu/simbad/sim-tap/sync`; note CDS primary `simbad.cds.unistra.fr` returned HTTP 404):

| Query Type | Parameters | Matches |
|---|---|---:|
| By identifier (`ident.id IN (...)`) | All 8 aliases | **0** |
| Cone search (15") | J2000 position | **0** |
| Cone search (60") | J2000 position | **0** |

### 1.5 VizieR Targeted Variability Catalogues & All-Catalogue Inventory

Evidence: [evidence/vizier-variability-catalogues.json](evidence/vizier-variability-catalogues.json) (checked `2026-12-01T10:50:56Z` – `10:52:30Z` via VizieR CfA mirror):

| Catalogue | Description | Radius (") | Status | Matches |
|---|---|---:|---|---:|
| `B/vsx/vsx` | AAVSO VSX (VizieR mirror) | 60.0 | ok | 0 |
| `B/gcvs/gcvs_cat` | General Catalogue of Variable Stars v5.1 | 60.0 | ok | 0 |
| `J/ApJS/249/18/table2` | Chen et al. (2020) ZTF Periodic Variables | 15.0 | ok | 0 |
| `J/ApJS/249/18/table3` | Chen et al. (2020) ZTF Suspected Variables | 15.0 | ok | 0 |
| `J/AJ/156/241/table4` | Heinze et al. (2018) ATLAS Variable Stars | 15.0 | ok | 0 |
| `II/366/catv2021` | ASAS-SN Variable Stars v2.1 | 30.0 | ok | 0 |
| `I/358/varisum` | Gaia DR3 Variability Summary | 15.0 | ok | 0 |
| `I/358/vclassre` | Gaia DR3 Variability Classification | 15.0 | ok | 0 |
| `I/358/vrmod` | Gaia DR3 Rotation Modulation | 15.0 | ok | 0 |
| `I/358/veb` | Gaia DR3 Eclipsing Binaries | 15.0 | ok | 0 |
| `J/AJ/164/251/table1` | Lu et al. (2022) ZTF Rotation Periods | 15.0 | ok | 0 |
| **`J/A+A/705/A247/catalog`** | **Arévalo et al. (2026) Custom ZTF photometry for classification** | **15.0** | **ok** | **1** |

**Unrestricted VizieR all-catalogue inventory (`radius = 5.0"`):**
- Total VizieR tables containing a row within 5" of the target: **40 tables** (`ok = True`).
- Among all 40 tables, **only `J/A+A/705/A247/catalog` is a variability/classification table**. The remaining 39 tables are astrometric, photometric, distance, stellar-parameter, or wide-binary catalogues (USNO-A/B, NOMAD, CMC14/15, GSC2.3, PPMXL, XPM, APOP, Gaia DR2/EDR3/DR3 distances & XP spectra, 2MASS, AllWISE, DENIS, SDSS DR9/DR16, PS1 DR2, TIC v8.2, DESI Legacy DR8, MoVeRS, Pristine DR1, Huson+ 2025, Verberne+ 2024, Turchi+ 2025, El-Badry+ 2021, Hwang+ 2022).

**Detailed record from `J/A+A/705/A247/catalog` (Arévalo et al. 2026, *A&A* 705, A247; `arXiv:2510.06898`):**
- `OID`: `1424_000430_zg_c13_q2` (`_r = 0.162"`, `RAJ2000 = 244.12348793906`, `DEJ2000 = +00.67438427374`)
- `magMean`: `18.52` (ZTF *g*-band), `nEpochs`: `104`, `TimeRange`: `1559.82 d`
- `Pvar`: `1.00000` (probability of variability = 1.000), `Std`: `0.045 mag`, `GPDRWtau`: `1.057 d`
- `predInitClass`: `variable` (`predInitClassProb = 0.637`)
- `predVarClass`: `Periodic` (`predVarClassProb = 0.613`)
- `predClass`: `Periodic-other` (`predClassProb = 0.737`)
- `CleanAgnCand`: `0`
- **No period column exists in this catalogue.**

**Detailed records from wide-binary and stellar-parameter tables:**
- `J/MNRAS/506/2269/catalog` (El-Badry et al. 2021) & `J/MNRAS/512/3383/table2` (Hwang et al. 2022):
  - `Source1 = 4408556953212027520` (`G=16.652`, `BP-RP=2.209`, `Plx=2.367 mas`)
  - `Source2 = 4408556884492545408` (`G=18.705`, `BP-RP=2.709`, `Plx=2.462 mas`, at `RA=244.13849 deg, Dec=+0.67021 deg`, ~56.1" away)
  - `sepAU = 23,690 AU`, `BinType = MSMS`, `R_chance_align = 0.0402`
- `J/ApJ/984/58/table1` (Huson et al. 2025, Gaia XP): `log Teff = 3.563 ± 0.001` (`Teff ≈ 3656 K`), `log g = 4.60 ± 0.02`, `[Fe/H] = -0.12`.
- `J/A+A/700/A195/catalog` (Turchi et al. 2025): `MLTeff = 3914 ± 59 K`, `MLlogg = 4.62 ± 0.08`, `ML[Fe/H] = -0.13`.

### 1.6 NASA ADS and Public Literature Searches

Evidence: [evidence/literature-apis.json](evidence/literature-apis.json) and [evidence/web-search-log.json](evidence/web-search-log.json):

| Source | Scope / Terms | Checked At (UTC) | Status | Result |
|---|---|---|---|---|
| NASA ADS API v1 | `"4408556953212027520"` | `2026-12-01T10:52:30Z` | **Unavailable (HTTP 401)** | Requires personal Bearer token |
| arXiv Public API | 7 aliases (`4408556953212027520`, `430213200005392`, `108802441234759712`, `1424_000430_zg_c13_q2`, `TIC 315624336`, `2MASS J16162963+0040278`, `AllWISE J161629.63+004027.8`) | `2026-12-01T10:52:31Z`–`10:52:37Z` | ok | 0 matches |
| OpenAlex Public API | Same 7 aliases | `2026-12-01T10:52:37Z`–`10:52:41Z` | ok | 0 matches |
| Web search (`site:ui.adsabs.harvard.edu` & general web) | Gaia DR3 ID, 2MASS ID, TIC ID, J2000 coordinates | `2026-12-01T10:51:03Z` | ok | 0 dedicated variable-star papers; confirmed bibliographic details of Arévalo et al. (2026, *A&A* 705, A247) |

---

## 2. Inferred Interpretation and Pre-VSX Implications

1. **Unregistered in VSX, but previously flagged as periodic variable in Arévalo et al. (2026)**:
   - Because `J/A+A/705/A247/catalog` already lists this star as `variable` / `Periodic` / `Periodic-other` (`Pvar = 1.000`) from ZTF *g*-band photometry, any human-reviewed VSX submission **must not claim this object as a wholly unreported variable star**.
   - However, Arévalo et al. (2026) is an AGN-focused automated Random Forest classification catalogue that **does not publish a period, an ephemeris, a physical stellar variability type (`ROT`/`BY`), a seasonal spot-evolution analysis, or independent multi-survey confirmation (ATLAS *c*/*o*-band)**.
   - Therefore, our multi-study evidence (`P = 0.634616–0.634618 d`, ZTF *g*/*r* seasonal amplitude/phase evolution, ATLAS Task 5424357 independent recovery, and Gaia DR3 early-M dwarf characterization) still represents a substantial, verifiable characterization suitable for a human-decided VSX entry—provided Arévalo et al. (2026, *A&A* 705, A247) is explicitly cited as prior discovery/classification context.
2. **Wide-binary context**:
   - Membership in a `23,690 AU` main-sequence wide binary (`R_chance_align = 0.0402`) with a fainter M-dwarf companion (`G = 18.705, BP-RP = 2.709`) does not cause photometric blending in ZTF or ATLAS (separation is ~56.1"), and provides an interesting physical context for investigating whether the fast rotation (`P = 0.6346 d`) reflects youth or an unresolved close binary subsystem.
3. **Candidate state**:
   - Retained as **`independently_supported`** (`candidates.json`). No promotion to `externally_confirmed` and no external submission are performed.

---

## 3. Not Verified / Unavailable Resources

- **Authenticated NASA ADS API full-text search**: Not executed because no personal ADS API Bearer token is configured (`HTTP 401 Unauthorized`). Web search of `ui.adsabs.harvard.edu` is a partial substitute only and does not guarantee full-text coverage.
- **CDS primary SIMBAD endpoint** (`simbad.cds.unistra.fr`): Returned HTTP 404 during this session; the CfA SIMBAD mirror (`simbad.cfa.harvard.edu`) was used instead.
- **Unindexed / non-VizieR / preprint / proprietary catalogues**: Machine-readable tables not ingested into VizieR (e.g., supplemental Zenodo/GitHub tables, papers under review, or private survey catalogues) were not exhaustively searched.
- **Absolute novelty**: Explicitly **not asserted**. Absence from VSX, SIMBAD, and the 11 classical variability catalogues proves only that the object was **not listed in those queried databases at `2026-12-01T10:52Z`**.
