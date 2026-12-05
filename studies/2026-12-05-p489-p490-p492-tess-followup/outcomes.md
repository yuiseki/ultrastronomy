# p489, p490 and p492 TGLC metadata outcome

- **Executed:** 2026-12-05T14:57:58.550703Z.
- **Service:** official MAST `Mast.Caom.Filtered`; provenance `TGLC`; exact target names `391490272`, `391255162`, `391706127`; requested observation/collection/provenance/target/sector/time/position columns.
- **Response:** HTTP 200, MAST status `COMPLETE`, 0 rows, 471 bytes, SHA-256 `61035bfb67aaa7c7dbda20fcaa7a11485f1824a703c6bea126928fed5fe9f3fd`.
- **Raw response:** not retained in Git.

The fixed one-query budget is exhausted. No product metadata or light curve was requested. This result means the exact TIC target-name query returned no TGLC rows for these candidates; it does **not** establish that TESS did not observe these sky positions. Per plan, there is no retry through Gaia-ID patterns and no bulk target-list or FFI access.

## TESS-SPOC metadata route

After committing `tess-spoc-addendum.md` (`3c7d0e3`), one separate official MAST query was made with provenance `TESS-SPOC` and exact TIC target names `[391490272, 391255162, 391706127]`.

- **Executed:** 2026-12-05T15:02:36.948836Z.
- **Response:** HTTP 200, MAST status `COMPLETE`, 0 rows, 471 bytes, SHA-256 `61035bfb67aaa7c7dbda20fcaa7a11485f1824a703c6bea126928fed5fe9f3fd`.
- **Raw response:** not retained in Git.

The one-query budget is exhausted; no product metadata or light curve was requested. This is an empty exact-TIC TESS-SPOC lookup, not evidence that TESS did not observe the fields. No alternate TIC/Gaia search or retry is made under this plan.

## Scientific status

All three candidates remain `unresolved`, and novelty remains `insufficiently_checked` because each unrestricted VizieR inventory is incomplete. p490 remains the highest-ranked target from existing ZTF evidence (r/g periods 0.740463/0.740496 d, 897/496 epochs, Gaia DR3 `204779784365334528` at 0.065 arcsec, TIC Tmag 15.485). p489 has a close r/g period match but a short 0.10265 d period and a second nearby TIC/Gaia source in the existing catalogue match, so alias and attribution review matter. p492 has a matching 1.7272 d period but a fainter TIC Tmag 16.508 and weaker g-band significance. Those are triage rankings, not independent validation or novelty conclusions.

Next feasible work is review of existing ZTF phased light curves and alias/neighbour evidence, and a one-time VizieR strategy only if a distinct documented service route can be validated and pre-registered. No ATLAS request is made while the novelty gate is incomplete.
