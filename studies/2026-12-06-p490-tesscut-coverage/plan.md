# p490 TESSCut sector-coverage metadata check

**Status:** prospective one-request metadata query. The candidate and coordinates come from previously committed ZTF/catalogue records; no TESS coverage result has been inspected for this plan.

## Fixed target and rationale

Target only the highest-ranked unresolved p489/p490/p492 candidate from the committed comparison: ZTFDR-702215100018559, Gaia DR3 204779784365334528, TIC 391490272. Existing records give ZTF periods 0.740463/0.740496 d in r/g, 897/496 epochs, and TIC Tmag 15.485. The exact-TIC TGLC and TESS-SPOC target-list lookups returned zero rows; that does not test whether its sky position falls in a TESS sector.

Use the already recorded VizieR TIC/Gaia match position RA=71.2705841°, Dec=+43.6400909° (J2000). Do not resolve the position again.

## Fixed query and budget

After this plan is committed, make exactly one HTTPS GET to the official MAST TESSCut sector endpoint `/tesscut/api/v0.1/sector` with only `ra=71.2705841` and `dec=43.6400909`. Use a 30-second timeout, no retry, and no authentication. Save only HTTP status, response byte count, SHA-256, and the returned sector/camera/CCD metadata fields; do not save the raw response body. Do not request products, cutouts, FFIs, or light curves under this plan.

## Interpretation and stop rules

- A returned sector means that the TESSCut metadata service identifies an observing sector/camera/CCD for this coordinate. It does not establish usable target photometry, source attribution, or an independent period recovery.
- An empty result means no sector was returned for this exact coordinate by this service; it is not proof about every TESS product or other independent survey.
- A timeout, non-200 response, or malformed body is a service failure and gets no retry under this plan.
- Any product availability or photometry request requires a separate plan committed before that new data is requested. Candidate scientific and novelty states do not change from this metadata query.

## External method reference

MAST documents this endpoint as a sky-position sector lookup at <https://mast.stsci.edu/tesscut/docs/getting_started.html>.
