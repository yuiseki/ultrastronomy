# HATS exploration patch p649

## Result

The frozen `periods2` v2 pipeline searched 9 eligible ZTF DR24 r-band light curves in the preregistered 0.08° cone centered at RA 4.9°, Dec −4.35°, in HATS partition `[5, 0, 4341]`. The per-object sequential threshold was `log10(FAP) < -11.5794`; 0 objects passed it. No candidate survived, and no external catalogue requests were made (`ULTRA_OFFLINE=1`).

The cone extraction loaded 178 r-band and 23 g-band light curves before quality and magnitude cuts. The patch took 5.33 seconds of recorded pipeline time. Cumulative eligible searches are 58,639 over 649 completed patches. This is a count of eligible light-curve searches; unique-source count is not established by this total.

This negative exploratory result applies only to the specified cone, magnitude range, quality cuts and frozen period search. It is not an estimate of the all-sky variable-star population, and it does not validate the empirical calibration of the FAP model. No discovery or independent confirmation is claimed.

## Reproduction

Set `ULTRA_HATS_DIR` to the existing local ZTF DR24 HATS store and run `reproduce.py` under an 8 GiB memory cap, no swap and a 400% CPU quota, with `ULTRA_OFFLINE=1`. The exact preregistered selection and threshold are in `plan.md`; the machine-readable run summary and per-object period results are in `evidence/`.
