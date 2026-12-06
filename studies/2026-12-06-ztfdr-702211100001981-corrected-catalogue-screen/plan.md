# Corrected catalogue checks for p662 survivor ZTFDR-702211100001981

## Fixed question

The p662 candidate at `(RA, Dec)=(70.7872314°, +42.2868805°)` has a locked ZTF r/g period near 23.824 d. The first p662 screen recorded a VSX HTTP 200 response that its JSON parser could not interpret and a SIMBAD HTTP 400. p663 work established two bounded corrections: use the AAVSO VSX API's documented XML output, and restrict the SIMBAD ADQL select list to known `basic` fields. This separate study preserves the original failures and asks whether corrected requests reveal a close catalogue counterpart.

## One request per service

Commit this plan and script before the requests. Make one VSX XML query in a 60 arcsec cone and one SIMBAD CSV TAP query in a 15 arcsec cone at the IDIA mirror. Use a 20 s and 30 s timeout respectively, cap each body at 2 MB, store UTC time/hash and compact matches only, then discard raw responses. Do not retry either endpoint. The old results remain in their original study.

Do not query VizieR: the earlier p662 attempt returned uninterpretable content, and the official mirror displayed rate limiting in the current session. No negative novelty conclusion can be drawn from these two corrected checks. Do not request ATLAS or change scientific support, novelty, external-registration or human-action states.

## Reading the result

Treat only close positional associations (≤5 arcsec) as possible source matches. A positive VSX match indicates prior registration; a SIMBAD/Gaia identifier without a variable classification does not validate periodicity. A more distant VSX object is only a nearby source. Full novelty remains `insufficiently_checked` until unrestricted VizieR is completed along with the required VSX and SIMBAD checks.
