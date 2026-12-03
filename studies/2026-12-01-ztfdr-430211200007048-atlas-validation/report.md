# Independent ATLAS validation: ZTFDR-430211200007048

The pre-registered ATLAS request (task 5425389) was retrieved and evaluated with the locked quality filters and `periods2` search. Raw data are stored outside the repository as `job5425389.txt` (SHA-256 `3f2c1197d795cfdc5aecc63576a0687ae7157c023877819a5e4b5b6c279c01ad`). The search code is [reproduce.py](reproduce.py); full measurements are in [atlas-validation.json](evidence/atlas-validation.json).

The ZTF period is 2.679229 d. ATLAS `o` recovered 0.570434 d (`log10 FAP = -13.825`), and `c` recovered 0.267221 d (`log10 FAP = -1.025`); neither matches the registered period, its half, or its double within 1%. The five-MAD `c` result (0.282296 d, `log10 FAP = -9.679`) is also a non-match. The pre-registered independent-support criterion therefore fails. The candidate remains `unresolved`; this result does not reject the ZTF signal.

This target has a Gaia neighbour at 6.26 arcsec, as noted in the plan; the ATLAS aperture may blend it. The data do not establish that blending explains the recovered period.

The similar strong 0.570 d peaks in this and task 5425362 may indicate a shared ATLAS cadence or analysis effect, but that explanation is untested and is not treated as a finding.
