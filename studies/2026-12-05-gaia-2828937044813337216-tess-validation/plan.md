# Independent TESS validation plan: Gaia DR3 2828937044813337216

- **Date:** 2026-12-05 UTC.
- **Status:** this plan is committed before downloading or opening any TESS pixel/flux data.
- **Source candidate:** ZTFDR-598204100004979, currently `unresolved`, from p251.
- **Identity:** Gaia DR3 2828937044813337216 propagated to J2000 at (344.4611745505937°, +16.55432276507111°). MAST TIC cone metadata matched TIC 217380286 to the Gaia source at <0.01 arcsec, Tmag 14.5834, contamination ratio 0.0003093. The earlier p251 Gaia query found no Gaia DR3 neighbour within 30 arcsec.
- **Independent data:** MAST TESSCut SPOC FFI pixel time series, position-matched rather than a TIC-targeted SPOC light curve. The metadata-only sector API identified sectors 56 (camera 1, CCD 2) and 83 (camera 1, CCD 2). No TESS flux product has been retrieved yet.
- **ZTF signal fixed from p251:** P=1.623919 d; median r=16.1981; r: 713 points, log10(FAP)=-17.572; g: P=1.623859 d, 497 points, log10(FAP)=-2.702, harmonic match. This plan tests only independent repeatability, not catalogue novelty.

## Frozen retrieval

Request exactly two 11x11-pixel SPOC FFI cutouts, centered at the Gaia-propagated coordinates, one each for sectors 56 and 83, using the MAST TESSCut `/api/v0.1/astrocut` endpoint with `ra`, `dec`, `x=11`, `y=11`, `units=px`, and explicit `sector`. Do not request `sector=All`, other sectors, or full-sector data. Save products outside Git. Record request URL/parameters, UTC, HTTP status, ZIP and FITS byte counts, SHA-256, product filenames, actual time coverage and cadence before analysis.

## Frozen extraction and period test

1. Read only the two returned FITS cutouts. Record primary/table headers and WCS. Map the target coordinate to the nearest pixel using the file WCS; report the pixel offset. If it falls outside the central 3x3 pixels or the cutout lacks finite timestamps, stop without a support claim.
2. Retain rows with `QUALITY == 0`, finite time/flux/error, positive background-subtracted flux, and positive uncertainty. Fixed aperture: central 3x3 pixels. Per cadence, subtract nine times the median flux of the outermost 11x11 border from the 3x3 sum. Record negative/non-finite rejections. No data-driven aperture search or detrending.
3. Convert positive background-subtracted flux to relative magnitudes; subtract the sector median separately. Run frozen `periods2.best_period` unchanged on each sector and on their combined series. Do not tune frequencies, masks, or cuts after seeing the periodograms.
4. **Independent-support criterion:** each sector separately must retain at least 50 points, span at least five cycles at P=1.623919 d, and blindly recover P or P/2 or 2P within 1% with `log10(FAP) < -3`; the combined result is reported as a consistency check. Also record aliases and sector-specific phase-folded light curves. If only one sector passes, keep the candidate unresolved under this plan.
5. Compare TESS cadence, precision and amplitude with the ZTF evidence. TESS data are an independent survey, but the result establishes only repeatable periodic flux at this position; it does not establish the physical class, catalogue novelty, source attribution beyond the documented pixel/crowding checks, or external confirmation.
6. Preserve both sectors' results, including null/non-recovery. Update only this follow-up study's candidate history if the fixed criterion passes; do not rewrite p251 or the ATLAS studies. Do not submit to VSX.

## Provenance and scope

TESSCut is documented by STScI as producing target-pixel cutouts from SPOC full-frame images. Record MAST product IDs/version and query provenance. The planned retrieval is limited to two small cutouts because the metadata shows two available sectors and the period is short enough to test in each. If either request fails or the returned product differs from the planned product, stop before changing the analysis; any changed retrieval/analysis needs a separately committed plan.
