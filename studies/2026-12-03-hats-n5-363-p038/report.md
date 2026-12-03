# Patch p038 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (71.300°, +42.800°)` with radius `0.08°`. The local partition supplied 2,265 r-band and 863 g-band records; 516 r-band objects met `catflags == 0` and the patch magnitude selection. All 516 were searched with the frozen `periods2` procedure in 1,241.3 seconds. The sequential patch threshold was `log10(FAP) < -10.88349790527052`; the cumulative searched count is 19,489.

## Outcome

Ten objects crossed the threshold. Nine were rejected during local triage or by an exact VSX positional match. The remaining object, `ZTFDR-702215400019731`, has `P_r = 0.762904 d`, `log10(FAP_r) = -27.013`, and matching `P_g = 0.762905 d`. It remains unresolved.

## External checks and limits

Live VSX and SIMBAD returned no positional match. Selected VizieR requests had timeouts or backend errors, and the unrestricted all-catalogue inventory did not complete (`complete: false`). Prior-literature novelty remains `insufficiently_checked`.

Pan-STARRS1 DR2 returned a mean-catalogue source with one detection, which cannot provide independent time-series validation. Gaia DR3 identity and isolation were not established. No ATLAS request was made because novelty and independent-validation prerequisites were not met. This object is an unresolved candidate, not a new or discovered object.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
