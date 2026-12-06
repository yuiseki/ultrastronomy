# Partition-wide r-band quality inventory: HATS Npix 10728

## Result

A single-partition streamed inventory of all 50,397 `filterid=2` catalogue rows found 2,637,464 finite non-null epoch records. Under the frozen p650/p651 cuts (`catflags == 0`, `hmjd < 61041`), 474,993 epochs remained. There were 5,524 objects with at least 20 clean epochs, but none with at least 100 clean epochs. Thus zero objects could pass the frozen period-search epoch requirement anywhere in this partition; the 15.5–18.2 magnitude condition was never reached.

This resolves the immediate p651 discrepancy at the partition level: p651's cone had no object with 20 clean r-band epochs, while the partition does contain some such objects elsewhere, but no source reaches the algorithm's 100-epoch threshold. No periods, FAP values, or candidate labels were computed. Per-bin counts are in `evidence/aggregate.json`; no source IDs or raw photometry were stored.

## Limits and next action

This diagnostic is post-hoc and applies to one already acquired partition. It shows a cadence/quality constraint for this partition under the current frozen selection; it does not identify the upstream cause or establish a pipeline defect. No further cone search in Npix 10728 is warranted under the existing 100-epoch rule. The next search should use another bounded HATS partition and first confirm from a committed plan that the exact object is within the transfer cap.
