# Exploratory yield follow-up: p613–p621

## Result

The canonical registry contains nine completed patches in the fixed interval, with 90 eligible r-band light-curve searches. It records zero raw threshold flags, zero rejections, zero candidate records and zero unresolved IDs. Runtime is recorded for all nine patches and sums to 309.67 seconds (5.16 minutes), giving 1,046 eligible searches per recorded compute hour and zero candidate records per recorded compute hour. These rates describe this selected retrospective slice only.

| HEALPix partition | Patches | Eligible searches | Runtime | Searches / recorded hour | Candidate records |
|---|---:|---:|---:|---:|---:|
| `[5, 0, 1902]` | 6 | 64 | 301.94 s | 763 | 0 |
| `[5, 0, 4341]` | 3 | 26 | 7.73 s | 12,109 | 0 |

The difference in searches per recorded hour is descriptive only. No partition produced a candidate, the sample is small, elapsed time varies greatly by patch, and region selection was not randomized. Therefore, this interval does not establish that partition 4341 is more scientifically productive or that either partition represents the sky population. p620’s cone contained no HATS rows; this is a local query result, not evidence that no stars or variables exist there.

## Decision and limits

Keep the frozen search, eligibility, and sequential threshold unchanged. The audit does not support a claim of discovery or an algorithm change. A future comparison of region-selection strategies should be prospectively planned and evaluated on a held-out set, reporting both candidate yield and independent novelty/validation outcomes. The current registry does not contain unique-source counts or external API request/wait-time data; these remain unavailable, not zero.

The analysis used registry metadata only. Reproduce it with:

```sh
uv run python studies/2026-12-06-yield-followup-p613-p621/summarize.py
```

Registry SHA-256: `1e1801aad097a1098ebe82303e2e074953e1d5a793a0f00d1b413e11fac250e3` (621 patches; cumulative 58,331 eligible searches).
