# Patch p047 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified ZTF DR24 HATS partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.600°, +44.400°)`, radius `0.08°`. The selection required strict `catflags == 0`, at least 100 good r-band epochs, and median r magnitude from 15.5 to 18.2. It included 2,294 r-band records and 791 g-band records; 497 r-band objects met the selection and were searched with the frozen `periods2` method.

For patch `k=47`, the sequential threshold was `log10(FAP) < -11.049695484`. Two stars crossed it. Both had a matching g-band period, but the live VSX check found a positional match for each within 0.11 arcseconds, so both were rejected as already catalogued. No unresolved candidate remained. The cumulative number of searched stars is 22,936; the cumulative Bonferroni threshold is `-10.0`. The computed records are in `evidence/discovery-summary.json`.

## Outcome and limits

The two flags were:

| ZTF DR24 light curve | ZTF r period | log10(FAP) | g period | VSX match |
|---|---:|---:|---:|---|
| `ZTFDR-743203400010515` | 3.962244 d | -36.200 | 3.963739 d | Gaia DR3 204884581566973312, 0.108″ |
| `ZTFDR-743203400012346` | 6.278245 d | -13.956 | 6.280939 d | Gaia DR3 204880664556799104, 0.099″ |

These are rediscoveries of catalogued variable sources for this search, not evidence of new objects. The all-catalogue VizieR query was skipped after each close VSX match. No independent-survey validation or ATLAS request was made.

## Reproduction

With the local HATS store available, run:

```sh
uv run --extra studies python studies/2026-12-03-hats-n5-363-p047/reproduce.py
```
