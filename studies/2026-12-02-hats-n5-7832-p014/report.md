# Exploratory discovery report: `hats-n5-7832-p014`

## Result

The search flagged one light curve under the threshold fixed in the plan. Live VSX places it 0.389 arcseconds from the listed variable V0492 Ser, with a catalogue period of 0.706503 days. The ZTF r- and g-band periods were 0.706508 and 0.706506 days. It is recorded as `rejected` for this search because the variability and period were already catalogued; no unresolved object remains from this patch.

## What was computed

The committed plan selected a 0.25-degree cone centred at RA 239.000°, Dec -2.300° in local ZTF DR24 HATS partition `[5, 0, 7832]`, with `catflags == 0`, at least 100 r-band epochs, and median r magnitude 15.5–18.2. The partition's 229,664,055 bytes matched its published MD5 (`8041fcd18308eaf477d7791b67c556a7`).

The frozen `periods2` search processed 167 eligible stars. For patch 14, the sequential alpha-spending threshold was `log10(FAP) < -9.5449358`; one star passed with `log10(FAP) = -64.377`. Its r-band light curve had 449 epochs and median magnitude 17.5679. The matched g-band light curve had 334 epochs and a period of 0.706506 days (`harmonic_match: true`).

The VSX query returned V0492 Ser (RRAB), whose catalogue period is 0.706503 days. The object is recorded with novelty `prior_period_or_catalogue:VSX_live_15` and registration status `registered_in_vsx`. The catalogue hit short-circuited SIMBAD and VizieR checks, so those were not completed. The Pan-STARRS check returned a parsing error and supplied no usable evidence. Neither result changes the catalogue-based rejection.

## Inference and limits

This patch contributes 167 more searched stars to the exploration total of 11,026. It did not leave a new or unresolved object to validate. The ZTF g band is useful as a consistency check here, but it is not independent-survey validation. No ATLAS request was made.

## Harness and skills

The plan says a candidate that fails the matched g-band same-period check is rejected. The implementation records `g_band.harmonic_match`, but does not add a rejection reason when that value is false. In this run the value was true, and the object was rejected because it was already listed in VSX, so the discrepancy did not change this patch's result. Future patches should make the implementation enforce that plan condition before relying on the g-band gate.

The Pan-STARRS check also failed to parse a response (`'list' object has no attribute 'get'`). Its output is not treated as evidence. The raw external response cache is intentionally excluded from the research record.
