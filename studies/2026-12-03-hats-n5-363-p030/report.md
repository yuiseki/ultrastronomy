# Patch p030 result: ZTF DR24 HATS Npix 363

## Scope and method

The search used the local MD5-verified partition `[5, 0, 363]` and the non-overlapping cone centered at `(RA, Dec) = (70.100°, +43.200°)` with radius `0.08°`. The local partition supplied 1,987 r-band and 728 g-band records; 432 r-band objects met `catflags == 0` and the patch magnitude selection. All 432 were searched with the frozen `periods2` procedure in 1,119.2 seconds. The sequential patch threshold was `log10(FAP) < -10.603966695368847`; the cumulative searched count is 16,508.

## Outcome

Eight objects crossed the threshold; five were rejected by local triage or a catalogue match. Three remain unresolved after local checks:

- `ZTFDR-702215300007015`: `P_r = 1.544855 d`, `log10(FAP_r) = -51.760`; `P_g = 1.544858 d`.
- `ZTFDR-702215300005845`: `P_r = 0.265788 d`, `log10(FAP_r) = -35.584`; `P_g = 0.531567 d`, consistent at the half/double harmonic.
- `ZTFDR-702215300006799`: `P_r = 0.691242 d`, `log10(FAP_r) = -23.485`; `P_g = 0.691243 d`.

## External checks and limits

VSX and SIMBAD returned no positional match within 15 arcseconds for these objects. One has a VSX variable 42.215 arcseconds away, a positional neighbour rather than an identity match. Selected VizieR requests timed out or returned backend errors, and the unrestricted all-catalogue inventory did not complete for any of the three. Their prior-literature novelty remains `insufficiently_checked`.

Pan-STARRS1 DR2 mean-catalogue results had 2, 7 and 75 detections, respectively; these queries did not recover independent epoch time series or periods. Gaia DR3 identity and isolation were not established. No ATLAS requests were made because novelty and independent-validation prerequisites were not met. These are unresolved candidates, not new or discovered objects.

Machine-readable results and cached external responses are in `evidence/discovery-summary.json` and `evidence/external-cache.json`.
