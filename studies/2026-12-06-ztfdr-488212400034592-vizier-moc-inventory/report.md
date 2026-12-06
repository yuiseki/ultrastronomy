# VizieR all-catalogue novelty follow-up: MOCServer inventory

## Result

The official CDS MOCServer responded to the fixed 5-arcsec target cone with HTTP 200. Its JSON response contained 722 dataset records. A single corrective metadata-only request (pre-registered in `plan-amendment.md` after the first response body was inadvertently discarded) also returned 722 records. Of those records, only the generic VizieR `CDS/P/DM/vizMine` density-map product was identified; the response exposed zero individual catalogue table IDs.

This is a negative result for the proposed MOCServer-to-table-list method. MOCServer coverage metadata is not a per-catalogue inventory for this target, so it cannot support the planned catalogue batches or a completeness claim. No VizieR catalogue search was performed. Candidate `Gaia DR3 4281707018268524928` remains `insufficiently_checked` for novelty; its independent ATLAS support is unchanged. The full response bodies were not stored. Compact status, counts and SHA-256 digests are in `evidence/moc-server-inventory.json`.

## Deviations and limitations

The first request succeeded but only its JSON structure and record count were printed; the body was not saved, requiring the one-time corrective metadata request recorded before it was made. Exact request timestamps were not captured. No further MOC retries are planned in this study. The MOC response can only identify a generic VizieR coverage map here, not individual catalogues.

## Next step

Use a separate preregistered method to obtain VizieR's own catalogue metadata or make one bounded all-catalogue query under the now-restored CDS service. Do not change the candidate state unless the full required novelty checks complete.

## Direct VizieR all-catalogue attempt

After preregistration in `plan-amendment-2.md`, one query to the official ASU TSV endpoint with `-source=*` returned HTTP 404. No catalogue response was received or retained. This is not a completed novelty search. The official CDS status notice found during this run specifically says the MOCServer was restored; the VizieR service page remains a separate notice describing degraded access (last updated 2026-11-09). Because the prior mirror attempts are already documented and the current VizieR query failed, no identical retries or mirror requests were made. Candidate novelty remains `insufficiently_checked`; no other state changed. The exact fixed query and outcome are in `evidence/vizier-asusearch-attempt.json`.
