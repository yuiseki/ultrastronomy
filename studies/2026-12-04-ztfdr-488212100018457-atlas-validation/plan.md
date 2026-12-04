# Independent ATLAS validation plan: Gaia DR3 `4281770583784770560`

- **Date:** 2026-12-04.
- **Status:** Frozen before any ATLAS output for this target is read.
- **Exploration candidate:** `ZTFDR-488212100018457` in `studies/2026-12-04-hats-n5-7605-p135/`.
- **Gaia DR3 identity:** `4281770583784770560`, matched at 0.068 arcsec. Gaia position is at epoch 2016.0. Applying the recorded proper motion (`pmRA=-1.801`, `pmDE=-17.694` mas/yr) back to J2000 gives RA `285.49873437°`, Dec `+5.64137420°`.
- **ZTF baseline:** clean r band, `P=1.723534 d`, `log10(FAP)=-41.71`; clean g band, `P=1.723630 d`, `log10(FAP)=-4.144`, harmonic match. The frozen p135 search used `catflags == 0`.
- **Novelty gate:** p135 reports `not_found_in_searched_catalogues`, with VSX, SIMBAD and unrestricted 5-arcsecond VizieR inventory complete. A VSX entry lies 55.059 arcsec away and is not a positional match to this source. External registration is still `not_registered_in_vsx_simbad`.
- **Crowding:** Gaia DR3 has no other source within 5 arcsec. The nearest listed neighbour is 5.700 arcsec away at `G=20.651`, 3.59 mag fainter than the target; this is a possible low-level contaminant to quantify. Other listed neighbours are at least 10.827 arcsec away. The Gaia target has RUWE `0.963`.
- **ATLAS request:** reduced images (`use_reduced=true`), `mjd_min=57200.0`, at the J2000 Gaia-propagated coordinates above. The service returns through its latest available epoch; the actual date span will be measured from the downloaded file. The machine queue was checked before planning and has no matching Gaia source or positional duplicate.

## Pre-registered analysis

1. Save the downloaded file outside git and record its task URL, retrieval time, byte size and full SHA-256. Record the actual MJD range and raw row count.
2. Analyse `o` and `c` independently. The primary clean cut is `err == 0`, `m > 0`, `dm > 0`, `dm <= 0.25`, `uJy > 0`, `duJy > 0`, `uJy/duJy >= 5`, and `chi/N <= 10`. Report each cut count, `mag5sig`, median uncertainty, and sensitivity against the ZTF amplitude.
3. Run frozen `periods2.best_periods` unchanged on each clean band with at least 50 epochs. **Independent support criterion:** at least one band has `n >= 50`, blind `log10(FAP) < -3`, and `periods.match(P_ATLAS, 1.723534) != "none"` (within 1% of `P`, `P/2`, or `2P`). Check aliases with the frozen daily/lunar masking. A targeted fit alone cannot establish support.
4. Fit the ZTF period `P=1.723534 d` and `2P=3.447068 d` in both bands; show phase-folded curves with uncertainties. Use ATLAS geocentric MJD for all ATLAS phase calculations and state it explicitly; do not silently mix with ZTF HMJD.
5. Quantify dilution/blending using the Gaia neighbours, especially the 5.700-arcsecond `G=20.651` source, and report whether the signal remains attributable to the target. If the blind criterion fails, keep the scientific state `unresolved`; reject as `not_reproduced` only if sensitivity is sufficient and both blind and targeted evidence fail.
6. Update only the scientific state supported by these criteria. Catalogue novelty and external registration remain the states recorded by p135; this study does not submit to VSX.

The reproducible analysis script and initial candidate history are committed with this plan before the ATLAS request is sent.
