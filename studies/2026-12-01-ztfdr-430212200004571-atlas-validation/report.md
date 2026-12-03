# Independent ATLAS validation: ZTFDR-430212200004571

The pre-registered ATLAS request (task 5425362) was retrieved and evaluated with the locked quality filters and `periods2` search. Raw data are stored outside the repository as `job5425362.txt` (SHA-256 `aea5b08682429da772c4ed7fc10bae487e66db567fd219c97a42612777907a9c`). The search code is [reproduce.py](reproduce.py); full measurements are in [atlas-validation.json](evidence/atlas-validation.json).

The ZTF period is 43.620473 d. ATLAS `o` recovered 0.570594 d (`log10 FAP = -13.706`), and `c` recovered 1.987784 d (`log10 FAP = -5.855`); neither matches the registered period, its half, or its double within 1%. Five-MAD results were likewise non-matching. The pre-registered independent-support criterion therefore fails. The candidate remains `unresolved`; this result does not reject the ZTF signal.

The similar strong 0.570 d peaks in this and task 5425389 may indicate a shared ATLAS cadence or analysis effect, but that explanation is untested and is not treated as a finding.
