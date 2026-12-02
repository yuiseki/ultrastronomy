# Threshold re-evaluation of the ten survivors, and a sequential rule

Exploratory: the rule below was chosen after the ten stars' false-alarm probabilities had been seen. For these ten it is a re-reading, not a test. It is fixed from patch p014 on.

## What was computed

`reevaluate.py` reads only committed files: each patch's recorded log10 FAP for its surviving stars (not recomputed), the registry's `n_searched` per patch, and the thresholds. The registry's recorded per-patch and cumulative thresholds agree with values recomputed from `n_searched`. Output: `evidence/thresholds.json`.

| Star | log10 FAP | Patch (k) | Per-patch threshold used | Cumulative threshold at the time (N) | Cumulative threshold now, N = 10,859 (-10) | Sequential rule |
|---|---:|---|---|---|---|---|
| ZTFDR-430213200005392 | -47.226 | p001 (1) | passes -8 | passes -8 (346) | passes | passes -7.840 |
| ZTFDR-482204300002267 | -13.421 | p004 (4) | passes -8 | passes -9 (2588) | passes | passes -9.222 |
| ZTFDR-430213100003325 | -40.324 | p006 (6) | passes -9 | passes -9 (4662) | passes | passes -9.641 |
| ZTFDR-482203300018724 | -9.636 | p006 (6) | passes -9 | passes -9 (4662) | fails | fails -9.641 |
| ZTFDR-430213100004619 | -39.749 | p007 (7) | passes -8 | passes -9 (5534) | passes | passes -9.689 |
| ZTFDR-430212200004362 | -16.185 | p010 (10) | passes -9 | passes -9 (8497) | passes | passes -10.313 |
| ZTFDR-430212300000794 | -11.094 | p010 (10) | passes -9 | passes -9 (8497) | passes | passes -10.313 |
| ZTFDR-430212200004571 | -11.375 | p011 (11) | passes -9 | passes -9 (9500) | passes | passes -10.122 |
| ZTFDR-430212100004332 | -34.940 | p013 (13) | passes -8 | passes -10 (10859) | passes | passes -10.087 |
| ZTFDR-430211200007048 | -16.900 | p013 (13) | passes -8 | passes -10 (10859) | passes | passes -10.087 |

The sequential rule, `src/ultrastronomy/exploration_registry.py`, `alpha_spending_log10_fap_threshold`:

    log10 FAP < -5 - log10(k (k + 1)) - log10(max(n_k, 1))

Patch k receives the share 1/(k(k+1)) of a total alpha of 10^-5, split equally among its n_k stars. The shares sum to K/(K+1) < 1 for any number of patches K, so the family-wise error stays below 10^-5 however many patches follow, without knowing future N, and a patch's threshold never changes once set. Tests: `tests/test_exploration_registry.py`.

## What is inferred

- Nine of the ten pass every version of the threshold, most by a wide margin.
- ZTFDR-482203300018724 (Gaia DR3 4408628451528557952, p006) passes only the thresholds that were in force when it was found. It fails both the cumulative threshold at today's N and the sequential rule, by 0.005 dex for the latter. Its survival depends on which multiple-testing rule is used, and that choice was made after seeing it. It should not be advanced to independent validation or any queue on the strength of its ZTF signal alone.
- The earlier statement that every survivor also passes the cumulative threshold (`studies/LEDGER_ISSUES.md`, issue 2) holds at the N of each patch but not at the current N.

## What was not checked

- Whether the white-noise FAP is calibrated. It is optimistic on real photometry (the rediscovery runs show this), so the bound of 10^-5 is nominal.
- Whether the state of ZTFDR-482203300018724 should change. Its `candidates.json` is unchanged: a statistical re-reading made after the fact is recorded here, not written back into the record.
- Three of the ten (ZTFDR-482204300002267, ZTFDR-430212300000794, ZTFDR-430212100004332) were prior-reported in catalogues; they are included for completeness and their novelty status is not affected.
