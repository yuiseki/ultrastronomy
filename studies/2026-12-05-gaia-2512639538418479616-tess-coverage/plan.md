# TESS coverage feasibility check: Gaia DR3 2512639538418479616

- **Date:** 2026-12-05. **Status:** exploratory archive-coverage check only. The ZTF signal and p403 catalogue-check outcomes are already recorded.
- **Question:** does TESSCut report FFI sectors covering the p403 source position with sufficient cadence and baseline to test the recorded `0.397781 d` ZTF period?
- **Target:** Gaia DR3 `2512639538418479616`, ZTF DR24 `ZTFDR-450205300001140`; fixed p403 coordinates `(28.9827328°, +3.4770718°)`, single 0.02° query radius. The p403 record identifies a second Gaia source at 7.214 arcsec (`G=16.530`) from the target (`G=17.012`); TESS's approximately 21-arcsec pixels make source attribution a material limitation.
- **Request scope:** one MAST/TESSCut sector-metadata query only. Record endpoint, parameters, UTC time, status, byte count, SHA-256 and sector/date rows. Do not request or download image cutouts or light curves.
- **Decision:** if no sectors are returned, stop. If a sector provides multiple cycles and useful cadence, assess whether a pixel-level extraction can distinguish the target from the 7.214-arcsec Gaia neighbor before proposing any TESS flux request. Metadata alone cannot support the periodic signal or change any candidate state. Any TESS pixels require a separate analysis plan committed before retrieval.
- **Limits and resources:** one request, no retry if it fails. This is neither a novelty search nor independent validation. Do not change scientific support, novelty, external registration or human-queue state. Run under the repository's memory and CPU limits; save only compact metadata and provenance.

The target and crowding values come from [p403 evidence](../2026-12-05-hats-n5-4463-p403/evidence/discovery-summary.json). TESSCut's service and products are documented by [MAST TESSCut](https://mast.stsci.edu/tesscut/docs/getting_started.html).
