# Patch p019 result: ZTF DR24 HATS Npix 10943

## Scope and method

The pre-registered cone was centered at `(RA, Dec) = (191.200°, -32.400°)` with radius `0.20°` in partition `[5, 10000, 10943]`. Its published partition MD5 matched (`fc365ebcb2db6a0a15275f43f7e1437b`). The run's sequential patch-19 threshold was `log10(FAP) < -7.57978359661681`, with `max(n_19, 1)` applied because no eligible objects were present.

## Outcome

The cone contained zero r-band and zero g-band source rows (`r_all=0`, `g_all=0`), so zero objects met the selection and no periods were tested. There are no candidates or novelty claims from this patch. The next search should move to a different non-overlapping cone with actual source coverage.

The run summary and partition integrity record are preserved in `evidence/`.
