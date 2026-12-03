# Patch p016 result: ZTF DR24 HATS Npix 7831

## Scope and method

This search covered the pre-registered cone centered at `(RA, Dec) = (244.300°, +1.100°)` with radius `0.20°` in partition `[5, 0, 7831]`. The selection contained 544 eligible r-band objects, from 4,214 r-band and 993 g-band cone rows. The input partition MD5 matched the published value (`2d54ffe8a0fddf7bef216bf863421fe5`).

The sequential patch-16 threshold was `log10(FAP) < -10.17016780373238`. The search completed 544/544 objects in 2,405.12 seconds.

## Outcome

Nine objects crossed the threshold. None survived triage as an unresolved candidate:

- Three matched existing VSX entries (`ZTFDR-482204400010335`, `ZTFDR-482204400007521`, `ZTFDR-430213200002190`).
- Two matched prior variability catalogues (`ZTFDR-482204400007729` in Lu+2022_ZTF; `ZTFDR-482204400024527` in VSX/GCVS/Gaia DR3 variability summary).
- Four were rejected by the pre-registered local alias/schedule and g-band period-match checks (`ZTFDR-482204400006673`, `ZTFDR-482204300017714`, `ZTFDR-482204400031590`, `ZTFDR-430213200000553`).

Therefore this patch contributes zero new or unresolved objects. The complete per-object evidence is in `evidence/discovery-summary.json`; `candidates.json` is empty and passes `ultra candidates` validation.

## Execution note

An earlier attempted run used the wrong partition and geometry due to copied script constants. That attempt was discarded and did not change the registry or ledger. The script was corrected and committed before the valid p016 run; the result above is solely from the planned Npix 7831 cone. The corrected run's partition hash, selection, threshold, and completion count are recorded in the evidence files.
