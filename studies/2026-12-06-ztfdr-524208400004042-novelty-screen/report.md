# Targeted catalogue screen for p670 survivor

This post-selection screen followed the committed plan in `plan.md` and made one bounded request to each of the three named services. It is an identity/novelty check only; it does not independently validate the period or complete all-catalogue novelty.

## Results

- **Gaia DR3:** one source within 5 arcsec, `3913188786930520064`, at 0.031 arcsec from the ZTF position. Gaia reports `phot_variable_flag=NOT_AVAILABLE`, `has_epoch_photometry=false`, G=17.574 and RUWE=0.938. This strongly supports a positional identity association but provides no Gaia epoch photometry or independent recovery of the 5.78-day signal.
- **AAVSO VSX (60 arcsec):** HTTP 200, but the response did not parse with the planned JSON schema (`AttributeError`). Only the response checksum was retained; no match count can be reported. This endpoint was not retried.
- **CfA SIMBAD (15 arcsec):** read timeout after the fixed 30-second request timeout; no match count can be reported. This endpoint was not retried.
- **Unrestricted VizieR:** deliberately not requested because the repository records recent incomplete responses and degraded-service incident; this is not a negative result.

The request timestamps, request/response SHA-256 values and machine-readable summaries are in [`evidence/catalogue-screen.json`](evidence/catalogue-screen.json). Raw service responses were not retained.

## Interpretation and state

The p670 signal remains scientifically **unresolved**: the ZTF r/g periods agree, but this screen contains no independent time-series measurement. Novelty remains **`insufficiently_checked`** because VSX parsing failed, SIMBAD timed out, unrestricted VizieR was not completed, and no literature review was done. External registration remains **`not_submitted`**. No ATLAS job was submitted because the novelty eligibility gate remains unmet. The Gaia match and its `NOT_AVAILABLE` variability flag do not establish that the Gaia source is or is not variable at the ZTF period.

## Next step

Do not repeat these endpoints absent a materially changed service condition or a corrected VSX response contract. A separate, preregistered study may assess a specific independent time-series archive only after checking target coverage and sensitivity; do not download a broad archive blindly. Human review is still required before any external registration.
