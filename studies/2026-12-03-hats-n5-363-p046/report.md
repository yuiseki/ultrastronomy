# Patch p046 result: ZTF DR24 HATS Npix 363

## Scope and method

The committed plan selected the cone centered at `(RA, Dec) = (72.400°, +44.400°)`, radius `0.08°`, in local HATS partition `[5, 0, 363]`. The runner checked the exploration registry and found no overlap with earlier cones. It queried the local partition using the strict `catflags == 0` filter and the planned magnitude range.

The selected cone contained zero r-band records and zero g-band records. Consequently zero stars met the search criteria, no period search ran, and no significance threshold was applied to any object. The registry's cumulative searched count remains 22,439. The machine-readable summary is `evidence/discovery-summary.json`.

## Outcome and limits

This is an empty-region result, not a search finding and not evidence that the region contains no variable stars. The local partition supplied no records for this cone. There are no flagged objects or candidates in this study. The run completed normally in 0.14 seconds.

The proposed coordinates were not covered by available local HATS light curves. Subsequent patch selection must first locate sky positions represented by the local partition before committing a new search plan. No external catalogue query or follow-up request was made.

## Reproduction

With the local HATS store available, run:

```sh
uv run --extra studies python studies/2026-12-03-hats-n5-363-p046/reproduce.py
```
