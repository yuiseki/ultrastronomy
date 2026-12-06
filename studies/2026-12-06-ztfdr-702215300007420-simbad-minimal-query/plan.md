# One corrected SIMBAD query for p663 survivor ZTFDR-702215300007420

## Question

Does SIMBAD list an object within 15 arcsec of the p663 position `(69.8189545°, +43.1639099°)`? Earlier p661/p662 SIMBAD TAP requests returned HTTP 400. Inspection of the saved query shows an unverified `bibcode` column selected from `basic`; this plan removes bibliography fields entirely and asks only for `main_id`, `ra`, `dec`, and `otype`. This is a diagnostic correction, not evidence that the previous failure had that cause.

## Single bounded attempt

Commit this plan and script before the request. Send one CSV TAP query to the officially documented IDIA SIMBAD TAP mirror with a fixed 15 arcsec cone, 30 second timeout and 1 MB response cap. Record status, timestamp, hash and compact position matches; discard the response body. Do not retry, switch endpoint or broaden the query in this study.

The request can help identify a nearby SIMBAD object but cannot complete novelty: VSX was only pre-screened for p663 and VizieR remains unavailable/rate-limited. A positive match is assessed by angular separation; an empty result does not prove absence. No independent light curve, ATLAS job, or candidate-state transition is part of this query.

## Source

[SIMBAD service status and IDIA TAP mirror](https://simbad.cds.unistra.fr/)
