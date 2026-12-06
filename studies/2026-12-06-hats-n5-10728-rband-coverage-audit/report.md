# p651 neighborhood r-band coverage audit

## Result

A bounded, post-hoc read of `filterid=2` rows in RA 239.7–241.0°, Dec −31.9 to −30.6° of HATS partition `[5,10000,10728]` found 13,652 catalogue rows and 709,436 finite non-null epochs. After applying `catflags == 0` and `hmjd < 61041`, 88,712 epochs remained, but no individual object had 20 clean epochs; consequently none reached 100 epochs or the planned magnitude cut. Periods and FAP were not computed, and the aggregate output contains no source IDs.

This explains the p651 extraction result for the audited rectangle: the limiting stage is per-object clean-epoch count. The available clean measurements are distributed across sources but do not meet the pipeline's 20-epoch preliminary floor in this neighborhood. This does not identify the survey-wide cause or establish a problem in other fields.

The scope was selected after p650/p651 had already returned zero eligible r curves. It is diagnostic and selection-biased, not an independent test or an estimate of ZTF DR24 quality. The reproduction and aggregate counts are in this directory; the input partition hash is in `studies/2026-12-06-hats-n5-10728-p650/evidence/input-manifest.json`.
