# Retrospective exploration-yield audit — result

The frozen summarizer read only the canonical exploration registry (SHA-256 `2829c0140e3c479254640ba677aea4e5ac102a60e2482885972cb037f1360743`): 540 patches, 57,453 eligible light-curve searches, 3,651 raw sequential/legacy threshold flags, 3,557 recorded rejections, and 94 post-triage candidate records. A recorded runtime is present for 539/540 patches and sums to 43.49 hours. Across those records this is 6,981 eligible searches/hour, 152.7 raw flags/hour, and 7.42 post-triage candidate records/hour.

These are registry-record counts, not five established discoveries: unique searched-source count is not stored, the 94 post-triage entries are not externally validated or novelty-complete, and an object can only be called new after the required checks. External API request counts and wait times are absent from this input, so they remain unavailable rather than zero. Full reproducible output is in [`evidence/metrics.json`](evidence/metrics.json).

## Partition comparison

| HEALPix partition | Patches | Eligible searches | Raw flags | Post-triage candidates | Candidate records / recorded hour | Raw flags / 1,000 searches |
|---|---:|---:|---:|---:|---:|---:|
| `(5,0,7832)` | 24 | 5,421 | 32 | 5 | 4.24 | 5.90 |
| `(5,0,1902)` | 25 | 351 | 5 | 2 | 3.38 | 14.25 |
| `(5,0,363)` | 107 | 30,730 | 359 | 68 | 2.77 | 11.68 |
| `(5,0,4463)` | 80 | 943 | 37 | 3 | 2.67 | 39.24 |
| `(5,0,7605)` | 76 | 5,868 | 3,073 | 7 | 0.73 | 523.69 |

Npix 7605 dominates raw flags but yields few candidates after triage: 3,073 of its flags were rejected and only seven candidate records remain. This reinforces the existing p020/high-alias concern; it does not identify the cause of the flags. Npix 7832 has the highest recorded candidate throughput in this snapshot, but that estimate rests on only five candidates and 24 historically selected patches. Npix 363 has the most candidate records because it accounts for 53.5% of all eligible searches; its higher absolute count is not evidence of a higher underlying variable-star rate.

The first 13 legacy-threshold patches contributed 10,859 searches and 10 candidate records in 1.85 recorded hours. The 527 sequential-rule patches contributed 46,594 searches and 84 candidate records in 41.63 hours. The eras differ in sky selection, patch sizes, thresholds, and follow-up history; these ratios are not a controlled comparison of the statistical rules.

## Selection and data limits

Patch locations were selected adaptively, with registry-overlap restrictions and a changing set of locally available HEALPix partitions. Eligible counts vary widely (median 34 per sequential-era patch). The per-partition rates therefore describe only this nonrandom search history. They must not be generalized to the sky population or treated as a causal regional effect.

For the next *exploratory* local patch, Npix 7832 is a reasonable compute-priority hypothesis because it has the highest historical candidate-record yield per recorded compute hour. This is not a confirmed optimum; preserve the frozen search and global sequential threshold, and compare the next outcome descriptively. The registry does not track external-request cost, novelty-complete candidates, independent-validation success, or unique-source counts, so it cannot measure end-to-end discovery efficiency.
