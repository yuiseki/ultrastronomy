# p652 cone coverage diagnostic

The p652 cone's bounded HATS query returned no catalogue rows for either filterid 1 or 2, even after the same bounding-box margin used by the extraction. No light-curve rows were available in the queried cone, so the p652 zero-eligible result reflects an empty local catalogue footprint at that position; it does not establish absence of astrophysical sources or explain the partition's survey footprint. No period/FAP calculation or source-level output was made.

The diagnostic used only the already-downloaded, MD5-verified partition and made no external requests. The result is `evidence/aggregate.json`. The p652 study record is preserved unchanged.
