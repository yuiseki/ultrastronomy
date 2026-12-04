# Independent ATLAS validation plan: Gaia DR3 `4281707018268524928`

- **Date:** 2026-12-04.
- **Status:** Exploratory follow-up plan. The p146 ZTF period, candidate coordinates, catalogue results and Gaia cross-match were already inspected. No ATLAS result or light curve for this target has been read.
- **Exploration candidate:** `ZTFDR-488212400034592` in `studies/2026-12-04-hats-n5-7605-p146/`.
- **Gaia DR3 identity:** `4281707018268524928`, matched at 0.094 arcsec. Gaia DR3 position is at epoch 2016.0 (`RA=285.88186921579°`, `Dec=+5.43010400695°`) with `pmRA=+5.708`, `pmDec=-0.279` mas/yr. Propagating linearly to J2000 gives `RA=285.88184373°`, `Dec=+5.43010525°`; ATLAS request coordinates use this propagated position.
- **ZTF baseline already known:** p146 searched `catflags == 0`; r band has 1042 epochs, `P=0.312283 d`, `log10(FAP)=-45.55`, median `r=15.8703`. The matched clean g band has 545 epochs, `P=0.312285 d`, `log10(FAP)=-7.638`, median `g=17.4121`.
- **Novelty gate:** p146 reports `not_found_in_searched_catalogues`; live VSX (60 arcsec), SIMBAD (15 arcsec), and unrestricted 5-arcsecond VizieR inventory all completed (32 tables). No variable-star or literature match was returned in those checks. This supports only absence from the searched catalogues, not a discovery claim. External registration remains `not_registered_in_vsx_simbad`.
- **Crowding:** Gaia DR3 reports target `G=15.772`, RUWE `0.989`. Within 7 arcsec, the only other listed Gaia source is 4.618 arcsec away at `G=19.905` (about 4.13 mag fainter); other listed sources in the 30-arcsecond query are at 12.851, 14.260 and 26.567 arcsec. The 4.618-arcsecond source is retained as a possible ATLAS blending contribution.
- **ATLAS request:** reduced images (`use_reduced=true`), `mjd_min=57200.0`, at the Gaia-propagated J2000 position above. The official API accepts `mjd_min` and returns through its latest available epoch; it has no `mjd_max` request field. The analysis window is explicitly capped at `MJD <= 61378.0` (UTC date 2026-12-04); any returned later rows will be excluded. The machine queue was checked for this Gaia source and coordinate; no duplicate job exists.

## Pre-registered analysis

1. Save the returned file outside git; record task URL, retrieval time, byte count, full SHA-256, raw row count and returned MJD range. Exclude rows after MJD 61378.0 from all analysis.
2. Analyse `c` and `o` separately. Primary clean cuts: `err == 0`, `m > 0`, `dm > 0`, `dm <= 0.25`, `uJy > 0`, `duJy > 0`, `uJy/duJy >= 5`, and `chi/N <= 10`. Report counts at each cut, `mag5sig`, median uncertainty and sensitivity relative to the ZTF source brightness and modulation.
3. On each band with at least 50 clean epochs, run frozen `periods2.best_periods` unchanged and report the blind best period and `log10(FAP)`. **Independent support criterion:** at least one band has at least 50 clean epochs, blind `log10(FAP) < -3.0`, and `periods.match(P_ATLAS, 0.312283) != "none"` (within 1% of `P`, `P/2` or `2P`). Check daily and lunar aliases with the frozen masking routines. A targeted fit alone cannot establish independent support.
4. Fit the predeclared `P=0.312283 d` and `2P=0.624566 d` separately in `c` and `o`, and plot phase-folded measurements with uncertainties. Use ATLAS geocentric MJD for all ATLAS phases; do not silently mix it with ZTF HMJD.
5. Quantify the possible blend from the Gaia source 4.618 arcsec away. If the blind criterion fails, keep the scientific state `unresolved`; change it to `rejected` with `not_reproduced` only if ATLAS sensitivity is shown adequate for the observed ZTF modulation and both blind and targeted evidence fail. Otherwise retain `unresolved`.
6. Update only the scientific-support state supported by the evidence. Catalogue novelty and external-registration states remain as recorded by p146; this study does not submit to VSX or any other catalogue.

The plan and initial candidate history must be committed before the ATLAS request is sent or any ATLAS output is read.
