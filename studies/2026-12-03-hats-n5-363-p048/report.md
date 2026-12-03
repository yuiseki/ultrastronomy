# Patch p048 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified ZTF DR24 HATS partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.600°, +44.200°)`, radius `0.08°`. The selection required strict `catflags == 0`, at least 100 good r-band epochs, and median r magnitude from 15.5 to 18.2. The cone contained 1,576 r-band and 579 g-band records; 320 r-band objects met the selection and were searched with the frozen `periods2` method.

For patch `k=48`, the sequential threshold was `log10(FAP) < -10.876587296`. Eight stars crossed it. Three were rejected for schedule aliases, two for close VSX matches, and three for a missing or non-matching g-band period. The categories overlap in the computed triage. No unresolved candidate remained. The cumulative searched count is 23,256; the cumulative Bonferroni threshold is `-10.0`. Machine-readable results are in `evidence/discovery-summary.json`.

## Outcome and limits

The strongest candidate-like signal, `ZTFDR-743203400015539`, had r period 2.553966 d (`log10(FAP) = -126.847`) and a matching g period of 2.554048 d; live VSX returned the same source at 0.025 arcseconds with a listed period of 2.5540201 d. Another VSX match was found at 0.068 arcseconds for `ZTFDR-743203400018746`. Both were classified as already catalogued. Other flags were rejected during local alias or cross-band screening.

No candidate remains for independent follow-up from this patch. The all-catalogue VizieR search was skipped for close VSX matches, and the three locally rejected objects did not receive external catalogue checks. No ATLAS request was made.

## Reproduction

With the local HATS store available, run:

```sh
uv run --extra studies python studies/2026-12-03-hats-n5-363-p048/reproduce.py
```
