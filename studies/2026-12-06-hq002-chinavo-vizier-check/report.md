# HQ-002 China-VO VizieR all-catalogue check — result

The single preregistered request to the official CDS-documented China-VO VizieR mirror ended with `URLError`. No HTTP status or response body was received (`0` bytes); elapsed wall time was 79.891 seconds against the 60-second client timeout. No retry or fallback was made. The parser had no VOTable or catalogue count to evaluate, so the all-catalogue search is incomplete under the locked rule.

This is evidence only that this endpoint did not return a usable response from this runtime on this attempt. It does not establish that the mirror is unavailable elsewhere, that the candidate is absent from a catalogue, or that the candidate is new. HQ-002 (`Gaia DR3 4408609661049194368`) remains independently supported by the pre-existing ATLAS study; its novelty remains `insufficiently_checked`. No candidate state or human action changed.

Only bounded request metadata and aggregate response fields are retained in [`evidence/attempt.json`](evidence/attempt.json). No response body, catalogue metadata, or catalogue rows were saved. The request is not repeated under this unchanged endpoint/runtime condition.
