# p157 VizieR all-catalogue recheck

## Result

The unrestricted 5-arcsecond VizieR cone check did not complete for any of the six p157 candidates. Each target was queried once at the primary host and once at the Strasbourg mirror. The primary returned read timeouts or truncated responses; the mirror returned HTTP 404 for every target. No valid VOTable was obtained, so there are no catalogue rows to interpret.

All six candidates therefore remain `insufficiently_checked` for prior literature. The successful p157 VSX and SIMBAD checks remain evidence only for those services. No novelty claim is supported, and no independent-data follow-up or ATLAS request is eligible under the workflow gate. This recheck did not read time-series data.

## Evidence and limits

Per-attempt URLs, retrieval times, errors, byte counts and hashes of partial bodies are recorded in `evidence/vizier-recheck.json`. Incomplete response bodies were discarded and are not committed. A response hash identifies only bytes received; it does not make a truncated response usable catalogue evidence.

The service failures do not establish that these objects are absent from VizieR catalogues. Further retries were stopped after the planned primary and mirror attempts. The service must return a complete VOTable before these candidates can pass the required catalogue check.

## Procedure note

The first implementation run encountered `http.client.IncompleteRead`; the script was updated to catch truncated responses and checkpoint each target. The corrected bounded run completed its six targets and recorded all failures. This is an exploratory retry designed after inspecting p157 results, not independent validation.
