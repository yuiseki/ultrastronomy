# Plan: unrestricted VizieR all-catalogue recheck for ZTFDR-488208100004459

Date: 2026-12-04. This plan and its query code must be committed before sending any VizieR request in this study.

## Object and existing evidence

This is an exploratory follow-up of the p089 survivor, `ZTFDR-488208100004459`, Gaia DR3 `4281299541833974016`. The p089 result reports a ZTF r-band period of 0.825356 d, matching g-band period 0.825863 d, no live VSX or SIMBAD match, and `insufficiently_checked` novelty because its unrestricted VizieR inventory did not complete. The Gaia DR3 match is 0.139 arcseconds from the ZTF position. The Gaia DR3 position is RA 285.84383176590°, Dec +4.32965541353° at epoch 2016.0; using its recorded proper motion (-0.471, -5.395) mas/year gives the query center RA 285.8438339°, Dec +4.3296794° at epoch 2000.0.

No independent-survey data will be read in this study. No ATLAS request will be made unless the novelty checks are complete.

## Query

Perform one unrestricted 5-arcsecond VizieR cone search, with no `-source` or keyword filter, using the same ordered list of six public mirrors and the VOTable endpoint as `studies/2026-12-02-vizier-allcatalogue-recheck/plan.md`:

```text
GET https://<mirror>/viz-bin/votable?-c=285.84383390%20%2B4.32967940&-c.eq=J2000&-c.r=5&-c.u=arcsec&-out.add=_r&-out.max=unlimited&-sort=_r&-oc.form=d
```

Mirrors are attempted sequentially in the order in `reproduce.py`, once each, with a 180-second total wall-clock limit per attempt and 15 seconds between attempts. The first completed stage 1 response ends the mirror search. Stage 2 requests the full rows of every stage 1 table flagged for variability by the fixed rules in `reproduce.py`, on the same mirror, once per table with the same time limit. All attempts, URLs, response metadata, parsing results, and raw VOTables are recorded; raw bodies remain ignored under `raw/`.

## Completion and interpretation

Stage 1 counts as complete only when the response is HTTP 200, parses as a VOTable ending in `</VOTABLE>`, contains no error, overflow, timeout, truncation or incompleteness indicator, and includes the Gaia DR3 row for source `4281299541833974016` in `I/355/gaiadr3`. A partial body or a response without that Gaia row is not a completed all-catalogue search. Every returned table and its closest separations are listed. Tables flagged by the fixed variability rules are read in stage 2; if any such detail request fails, the conclusion remains conservative and is reported as incomplete for variability attribution.

If the all-catalogue search completes and no returned row reports a prior period, variability class or variability flag for this Gaia source, this study may update the VizieR component to `not_found_in_searched_catalogues`. Any positive match is named and classified under the workflow's separate prior-literature statuses. A failed or incomplete stage 1 leaves the status `insufficiently_checked`. This status does not itself establish novelty, independent support, or discovery.

No catalogue submission, external message, or ATLAS request is part of this study.
