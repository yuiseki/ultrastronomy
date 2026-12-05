# Independent ATLAS validation plan: Gaia DR3 `2828937044813337216`

- **Date:** 2026-12-05.
- **Status:** Frozen before any ATLAS output for this target is read.
- **Exploration candidate:** `ZTFDR-598204100004979` in `studies/2026-12-05-hats-n5-5025-p251/`.
- **Gaia DR3 identity:** `2828937044813337216`, matched at 0.044 arcsec. Gaia position is at epoch 2016.0: RA `344.46116352005°`, Dec `+16.55422505396°`; proper motion `pmRA=-2.379`, `pmDE=-21.985` mas/yr. Linear propagation to J2000 gives RA `344.46117455°`, Dec `+16.55432277°`.
- **ZTF baseline:** clean r band, `P=1.623919 d`, `log10(FAP)=-17.572`, 713 points, median magnitude 16.1981. Clean g counterpart has `P=1.623859 d`, `log10(FAP)=-2.702`, 497 points, harmonic match. The frozen p251 search used `catflags == 0`.
- **Novelty gate:** p251 reports `not_found_in_searched_catalogues`; VSX 60", SIMBAD 15", and unrestricted VizieR 5" inventory completed (26 tables). The separately targeted `I/358/vrmod` query errored, but the all-catalog inventory completed. External registration remains `not_registered_in_vsx_simbad`.
- **Crowding:** Gaia DR3 30" query returned only the target; no other source within 7". Target has `G=15.812`, `RUWE=1.089`.
- **ATLAS request:** reduced images (`use_reduced=true`), `mjd_min=57800.0`, at the J2000 Gaia-propagated coordinates above. The service returns through its latest available epoch; measure the actual date span from the downloaded file. The machine queue and local ATLAS directory were checked before planning and show no existing task/file for this source.

## Pre-registered analysis

1. Save the downloaded file outside git and record its task URL, retrieval time, byte size and full SHA-256. Record actual MJD range and raw row count.
2. Analyse `o` and `c` independently. Primary clean cut: `err == 0`, `m > 0`, `dm > 0`, `dm <= 0.25`, `uJy > 0`, `duJy > 0`, `uJy/duJy >= 5`, and `chi/N <= 10`. Report each cut count, `mag5sig`, median uncertainty, and sensitivity against the ZTF amplitude.
3. Run frozen `periods2.best_periods` unchanged on each clean band with at least 50 epochs. **Independent support criterion:** at least one band has `n >= 50`, blind `log10(FAP) < -3`, and `periods.match(P_ATLAS, 1.623919) != "none"` (within 1% of `P`, `P/2`, or `2P`). Check aliases with the frozen daily/lunar masking. A targeted fit alone cannot establish support.
4. Fit ZTF `P=1.623919 d` and `2P=3.247838 d` in both bands; show phase-folded curves with uncertainties. Use ATLAS geocentric MJD for all ATLAS phase calculations and state it explicitly; do not silently mix with ZTF HMJD.
5. Quantify dilution/blending using Gaia neighbours within 7" and out to 30", and report whether the signal remains attributable to the target. If the blind criterion fails, keep the scientific state `unresolved`; reject as `not_reproduced` only if sensitivity is sufficient and both blind and targeted evidence fail.
6. Update only the scientific state supported by these criteria. Catalogue novelty and external registration remain the states recorded by p251; this study does not submit to VSX.

The reproducible analysis script and initial candidate history must be committed with this plan before the ATLAS request is sent.
