# Pre-Registered Independent ATLAS Validation Plan: Gaia DR3 `4408609661049194368` (`ZTFDR-430213100003325`)

- **Locked Before Data Retrieval**: `2026-12-01` (UTC) — prior to submitting or reading ATLAS Forced Photometry output.
- **Target Identity**:
  - Gaia DR3 `source_id`: `4408609661049194368`
  - ZTF DR24 OIDs: `ZTFDR-430213100003325` (*r*), `ZTFDR-430113100002355` (*g*)
  - J2000 Coordinates (PM-propagated): `RA = 245.359139 deg` (`16 21 26.193`), `Dec = +0.812494 deg` (`+00 48 44.98`)
  - Neighbour isolation: 0 Gaia DR3 neighbours within `17.4"` (well outside ATLAS `7"` indicative footprint)
- **Prior Exposure**: ZTF DR24 `catflags == 0` (*r* `n=545`, $P = 0.663738\text{ d}$, $\log_{10}\text{FAP} = -40.324$; *g* `n=340`, $P = 0.663738\text{ d}$, $\log_{10}\text{FAP} = -7.935$). Zero prior variability reports found across live VSX, SIMBAD, VizieR (36 tables; Arévalo+ 2026 = `nonvar-star`), arXiv, OpenAlex, and web search.

## Fixed ATLAS Request Parameters
- **Service**: ATLAS Forced Photometry Server (`https://fallingstar-data.com/forcedphot/queue/`)
- **Image Type**: Reduced images (`use_reduced = true`)
- **MJD Range**: `mjd_min = 57200.0` to latest available epoch
- **Queue Tracking**: `studies/atlas-job-queue.json` (job key `gaia-4408609661049194368-reduced`)

## Pre-Registered Quality Filters & Acceptance Rule
1. **Per-band (`c` and `o`) quality selection**:
   - `err == 0`, `m > 0`, `dm > 0`, `uJy > 0`, `duJy > 0`, `uJy / duJy >= 5.0`, `dm <= 0.25`, `chi/N <= 10.0`
   - Report counts before/after filtering and check sensitivity with/without 5-MAD clipping.
2. **Time-scale discipline**:
   - Keep raw ATLAS `MJD` explicit; convert to `HJD` via `astropy` heliocentric light-travel time before phase comparison against ZTF `HMJD + 2400000.5`.
3. **Blind period search & target periods**:
   - Run frozen `periods2.best_period` blindly on `o`-band and `c`-band separately ($n \ge 50$).
   - Target periods: $P = 0.663738\text{ d}$ and $2P = 1.327476\text{ d}$.
   - Match tolerance: within `1.0%` of $P$, $2P$, or $P/2$.
4. **Promotion rule**:
   - Promote candidate state `unresolved -> independently_supported` **only if** at least one ATLAS band blindly recovers $P$ (or harmonic $2P$ / $P/2$) within `1.0%` with $\log_{10}\text{FAP} < -5.0$, away from daily/lunar aliases, and with coherent phase-folded morphology.
   - Otherwise retain `unresolved` (or `rejected:not_reproduced` only if sensitivity clearly exceeds the expected `0.07–0.11 mag` optical amplitude with no detection).
