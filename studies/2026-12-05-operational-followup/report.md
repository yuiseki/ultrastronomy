# Research-state and candidate-priority snapshot

Snapshot of the canonical exploration registry and ATLAS queue on 2026-12-05. The registry contains 500 completed patches and 56,991 eligible r-band light-curve searches. This is not a count of unique stars.

## Recent exploration efficiency

P489–p500 searched 1,023 eligible light curves across 12 patches, producing 15 raw threshold flags, 11 triage rejections, and four unresolved survivors. Summed per-patch wall-clock time from the run logs is 3,661.3 seconds, about **1,006 eligible searches per wall-clock hour**. The runs also generated 78 distinct external-result cache entries (52 targeted VizieR entries and four unrestricted VizieR-inventory entries); the cache does not preserve request duration, so API wait time cannot be separated from computation. All four unrestricted inventories are incomplete. Thus this batch yielded **zero novelty-complete candidates and zero newly independently supported candidates**. The four surviving records are unresolved workload, not four discoveries.

The 12 searches all sampled nearby cones in Npix 363 under the existing deterministic strategy. This compact recent batch is strongly selected in sky position and observing footprint; its yield and throughput cannot be generalized to the full sky or used as an unbiased comparison between sky regions.

## Follow-up ranking

Rank is for the next *independent-data availability and source-attribution review*, not a claim of astrophysical reality. All four candidates remain `unresolved`, `insufficiently_checked` for unrestricted novelty, and unregistered.

| Priority | ZTF ID / Gaia DR3 | ZTF r / g periods (days) | r/g points; nominal log10 FAP | Existing cross-checks and constraint |
|---|---|---|---|---|
| 1 | `ZTFDR-702215100044066` / `204768441352883968` | 0.102647 / 0.102648 | 897 / 495; -12.858 / -5.627 | Clean local triage; Gaia match 0.082″, TIC 391255162 (Tmag 15.374); PS1 mean result reports 74 detections. Strongest g-band nominal signal in this set. Full VizieR inventory incomplete. |
| 2 | `ZTFDR-702215100018559` / `204779784365334528` | 0.740463 / 0.740496 | 897 / 496; -20.501 / -4.894 | Clean local triage; Gaia match 0.065″, TIC 391490272 (Tmag 15.485); PS1 mean result reports 68 detections. Full VizieR inventory incomplete. |
| 3 | `ZTFDR-702215400013147` / `204468553853785344` | 14.969350 / 14.996559 | 900 / 497; -17.768 / -3.297 | Clean local triage; Gaia match 0.050″, RUWE 1.431, TIC 391408740 (Tmag 15.493); PS1 mean result has one detection only. TESS metadata request returned a complete 14-row page but a parser failed before TESS filtering; coverage is unknown. Full VizieR inventory incomplete. |
| 4 | `ZTFDR-743203400002775` / `204904574637476096` | 1.727203 / 1.727412 | 808 / 486; -15.578 / -3.203 | Clean local triage; Gaia match 0.148″, TIC 391706127 (Tmag 16.508); PS1 mean result reports 69 detections. Full VizieR inventory incomplete. |

P489 is ranked first because it combines close Gaia/TIC association, the strongest g-band nominal significance in this four-object set, and the largest recorded PS1 detection count among the four. This is a follow-up prioritization heuristic, not a validation statistic: PS1 mean photometry does not contain the individual epochs required to establish a period. P500's long period is an independent line of interest, but the weak g-band nominal result and one PS1 detection lower its current rank. MAST coverage for p500 remains unknown because the response body was not retained and the one-request study was not retried.

No ATLAS task was opened for any of these four: the required unrestricted VizieR inventory remains incomplete, and novelty is not established. A future validation plan should first finish a defensible bounded novelty check, pre-register period/recovery tolerances, record the Gaia/TIC/neighbor contamination model, and then acquire only the most relevant independent time-series source. No catalogue registration or candidate promotion was made.

## Canonical queue and high-novelty subset

`studies/atlas-job-queue.json` has 10 jobs, all validated: **6 `independently_supported`, 4 `unresolved`, 0 queued/submitted**. The separate set of 10 `novelty_candidate_ids` maps to five independently supported queue records, four unresolved queue records, and `ZTFDR-482203300018724`, which has no ATLAS job and fails the current sequential threshold. Within those ten, three catalogue checks are incomplete (two unresolved and one independently supported, HQ-003); the remaining seven have completed novelty checks. Queue verdict, candidate novelty, external registration, and human-work state remain distinct.

## Immediate research path

1. Correctly inspect a MAST metadata response for the higher-ranked p489 TIC only under a new precommitted one-request plan; do not reuse the failed p500 response as a non-detection.
2. Find an operationally distinct, bounded catalogue-index method before any further VizieR call. Two different metadata routes timed out once each; both are now stopped.
3. Keep `periods2` unchanged. The small p020/p016 white-noise pilot shows a selected-source nominal FAP excess but zero captures by the 0.19956 d alias among 600 idealized injections; a blind correlated-noise evaluation is required before considering an algorithm version.
4. Use the deterministic patch harness for the routine loop; reserve review for novelty completeness, signal attribution, unexpected signatures, and scientific interpretation.
