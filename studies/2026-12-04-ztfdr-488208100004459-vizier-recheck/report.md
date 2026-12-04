# VizieR all-catalogue recheck: ZTFDR-488208100004459

## Result

The planned unrestricted 5-arcsecond VizieR search did not complete on any mirror. The VizieR novelty component remains `insufficiently_checked`; the object is not a novelty candidate and no discovery claim follows.

## What was computed

One round queried six mirrors sequentially, with a 180-second limit per request. Five failed before returning a complete VOTable: CDS returned HTTP 404; the CfA mirror returned HTTP 200 but ended in an `IncompleteRead` after 7,825 bytes; IUCAA and NAO timed out; China-VO refused the connection. IDIA returned a 1,322,878-byte partial VOTable after 167.8 seconds. It reported 464 catalogues examined; 251 tables closed before the body ended inside `B/psr/psr`. The partial response is preserved under ignored `raw/` and summarized in `evidence/vizier-allcatalogue.json`. It does not include a closing VOTable tag, so it fails the plan's completion test. No stage 2 table-detail query ran.

The partial response is not a catalogue-wide result. It does not support a conclusion that prior variability reports are absent. VSX and SIMBAD had no match in the earlier p089 check, but those checks do not replace the missing all-catalogue result.

## Not checked

- VizieR catalogues after the cut in the IDIA response, including tables that may report variability.
- Independent non-ZTF period recovery. No ATLAS request was made because catalogue novelty remains incomplete.
- Any registration or external confirmation.
