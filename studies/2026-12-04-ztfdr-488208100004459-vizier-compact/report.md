# Compact VizieR all-catalogue recheck: ZTFDR-488208100004459

## Result

The planned unrestricted 5-arcsecond VizieR search did not complete on any of the six queried mirrors, even with column descriptions omitted. The VizieR novelty component remains `insufficiently_checked`. This object is not counted as a novelty candidate, and no discovery claim follows.

## What was computed

One sequential round queried CDS, CfA, IUCAA, China-VO, IDIA and NAO, with a 180-second per-request limit, unlimited rows, and `-out.meta=hu`. CDS returned HTTP 404. CfA returned HTTP 200 but the body ended in `IncompleteRead` after 28,307 bytes. IUCAA and NAO timed out, China-VO refused the connection, and IDIA exceeded the 180-second limit. No complete VOTable was returned, so no all-catalogue inventory or table-detail queries could be inspected. The attempt details are in `evidence/vizier-allcatalogue.json`; raw responses, where any were received, remain under ignored `raw/`.

The previous unrestricted attempt is recorded in `studies/2026-12-04-ztfdr-488208100004459-vizier-recheck/`. Since omitting descriptions did not produce a completed response, the evidence still cannot establish the absence of prior variability reports. The earlier VSX and SIMBAD checks do not substitute for the missing all-catalogue result.

## Not checked

- VizieR catalogues as a complete inventory, including any tables not returned by these attempts.
- Independent recovery of the signal in a non-ZTF time series. No ATLAS request was made because catalogue novelty remains incomplete.
- External registration or confirmation.
