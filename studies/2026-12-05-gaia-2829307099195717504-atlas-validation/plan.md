# Independent ATLAS validation plan: Gaia DR3 `2829307099195717504`

- **Date:** 2026-12-05.
- **Status:** Frozen before any ATLAS output for this target is read.
- **Exploration candidate:** `ZTFDR-598208400012345` in `studies/2026-12-05-hats-n5-5025-p238/`.
- **Gaia DR3 identity:** `2829307099195717504`, matched at 0.092 arcsec. Gaia position is at epoch 2016.0: RA `344.67244056734°`, Dec `+17.70356043299°`; proper motion `pmRA=-22.583`, `pmDE=+1.975` mas/yr. Linear propagation to J2000 gives RA `344.67254593°`, Dec `+17.70355166°`.
- **ZTF baseline:** clean r band, `P=48.764953 d`, `log10(FAP)=-12.493`, 703 points, median magnitude 16.5155. Clean g counterpart has `P=48.840366 d`, `log10(FAP)=-1.586`, 497 points, harmonic match. The frozen p238 search used `catflags == 0`.
- **Novelty gate:** p238 reports `not_found_in_searched_catalogues`; VSX 60", SIMBAD 15", and unrestricted VizieR 5" inventory completed (37 tables). The separately targeted `I/358/vrmod` query errored, but the all-catalog inventory completed. External registration remains `not_registered_in_vsx_simbad`.
- **Crowding:** Gaia DR3 has no other source within 7". The nearest source in the 30" query is 23.567" away at `G=17.416`; target has `G=16.189`, `RUWE=0.973`.
- **ATLAS request:** reduced images (`use_reduced=true`), `mjd_min=57800.0`, at the J2000 Gaia-propagated coordinates above. The service returns through its latest available epoch; measure the actual date span from the downloaded file. The machine queue and local ATLAS directory were checked before planning and show no existing task/file for this source.

## Pre-registered analysis

1. Save the downloaded file outside git and record its task URL, retrieval time, byte size and full SHA-256. Record actual MJD range and raw row count.
2. Analyse `o` and `c` independently. Primary clean cut: `err == 0`, `m > 0`, `dm > 0`, `dm <= 0.25`, `uJy > 0`, `duJy > 0`, `uJy/duJy >= 5`, and `chi/N <= 10`. Report each cut count, `mag5sig`, median uncertainty, and sensitivity against the ZTF amplitude.
3. Run frozen `periods2.best_periods` unchanged on each clean band with at least 50 epochs. **Independent support criterion:** at least one band has `n >= 50`, blind `log10(FAP) < -3`, and `periods.match(P_ATLAS, 48.764953) != "none"` (within 1% of `P`, `P/2`, or `2P`). Check aliases with the frozen daily/lunar masking. A targeted fit alone cannot establish support.
4. Fit ZTF `P=48.764953 d` and `2P=97.529906 d` in both bands; show phase-folded curves with uncertainties. Use ATLAS geocentric MJD for all ATLAS phase calculations and state it explicitly; do not silently mix with ZTF HMJD.
5. Quantify dilution/blending using Gaia neighbours within 7" and out to 30", and report whether the signal remains attributable to the target. If the blind criterion fails, keep the scientific state `unresolved`; reject as `not_reproduced` only if sensitivity is sufficient and both blind and targeted evidence fail.
6. Update only the scientific state supported by these criteria. Catalogue novelty and external registration remain the states recorded by p238; this study does not submit to VSX.

The reproducible analysis script and initial candidate history must be committed with this plan before the ATLAS request is sent.
