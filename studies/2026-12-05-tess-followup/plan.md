# TESS archive suitability and independent validation plan

**Date:** 2026-12-05 UTC  
**Status:** prospective plan. No TESS archive query or TESS time-series data has been read for these targets.

## Targets and rationale

1. **Primary:** Gaia DR3 2828937044813337216 (`ZTFDR-598204100004979`), J2000 (344.46117455°, +16.55432277°), ZTF P=1.623919 d, median r=16.1981. The committed Gaia query reports no other Gaia source within 30 arcsec.
2. **Secondary:** Gaia DR3 2829307099195717504 (`ZTFDR-598208400012345`), J2000 (344.67254593°, +17.70355166°), ZTF P=48.764953 d, median r=16.5155. The nearest reported Gaia neighbour is 23.567 arcsec away; any TESS aperture result must account for this separation relative to the TESS pixel scale.

Both already have completed novelty checks, frozen validation plans, and queued ATLAS jobs. These TESS checks are an alternative independent-data path, not a replacement for or modification of the ATLAS plans.

## Frozen archive-first procedure

1. Query only MAST/TESS observation and product metadata around the stated Gaia-propagated positions, matching candidate TIC entries within 5 arcsec. Record endpoint, query parameters, UTC retrieval time, status, response SHA-256, sector, product type, cadence, and time coverage. Do not fetch any light curve or target-pixel file during this inventory step.
2. For the primary 1.623919 d candidate, proceed to the smallest available TESS time-series product only if it has at least 50 usable epochs spanning at least 5 cycles and a candidate-target association within 5 arcsec. Prefer a target-pixel product if the catalogued aperture could include a neighbour.
3. For the secondary 48.764953 d candidate, proceed only if metadata shows at least 3 cycles of baseline (146.3 d total) across usable sectors and a pixel-level or documented aperture/crowding assessment can evaluate the 23.567-arcsec neighbour. If not, record TESS as unsuitable for this period/source and do not download products.
4. If the gates pass, commit a separate target-specific validation plan before downloading any time-series or pixel data. Freeze the exact products, detrending choices, quality flags, cadence, and acceptance criteria before reading their flux values. No detrending choices may be tuned from the resulting periodogram.
5. Use the unchanged `periods2` blind search on the selected TESS series. Independent support requires at least 50 usable epochs, `log10(FAP) < -3`, and a blind period matching the ZTF period or its P/2 or 2P harmonic within 1%; assess TESS systematics and crowding separately. A matching peak in an ordinary blended aperture alone is insufficient for the secondary target.
6. Preserve downloaded data outside Git. Record MAST product identifiers, data-release/version, query provenance, retrieval time, byte size and SHA-256; commit only allowed derived evidence and report the data-use terms. Keep null results and do not change the ATLAS queue or candidate state absent a completed target-specific study.

## Scope limits

This is an archive-availability and independent-validation plan, not a discovery claim. A lack of coverage or insufficient baseline is a survey limitation, not evidence against variability. Do not query other surveys or fetch products unless the MAST metadata gates above fail and a separate plan is committed first.
