# Patch p051 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified ZTF DR24 HATS partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.800°, +44.000°)`, radius `0.08°`. The selection required strict `catflags == 0`, at least 100 good r-band epochs, and median r magnitude from 15.5 to 18.2. The cone contained 2,658 r-band and 992 g-band records; 609 r-band objects met the selection and were searched with the frozen `periods2` method.

For patch `k=51`, the sequential threshold was `log10(FAP) < -11.208190812`. One star crossed it. Its g-band period did not match, so it was rejected at local triage. No unresolved candidate remained. The cumulative searched count is 24,720; the cumulative Bonferroni threshold is `-10.0`. Machine-readable results are in `evidence/discovery-summary.json`.

## Outcome and limits

`ZTFDR-702214200009746` was flagged at an r-band period of 0.105037 d (`log10(FAP) = -33.783`). Its g-band period was 0.117365 d and did not meet the pre-set harmonic-match criterion. It was rejected for insufficient cross-band support; external novelty checks were not run. This patch supplies no candidate for independent follow-up.

## Reproduction

With the local HATS store available, run:

```sh
uv run --extra studies python studies/2026-12-03-hats-n5-363-p051/reproduce.py
```
