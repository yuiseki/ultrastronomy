# Unrestricted VizieR inventory recheck

## Result

We retried the planned 5-arcsecond all-catalogue VizieR query for three candidates whose earlier inventory requests had timed out. None returned a complete VOTable. The CfA endpoint closed each response mid-stream (`IncompleteRead`, partial payloads of 908,945, 1,134,225, and 990,865 bytes); the Strasbourg mirror returned HTTP 404 for all three. The exact query URLs, errors, and completion flags are in `evidence/inventory-results.json`.

The catalogue check therefore remains incomplete for Gaia DR3 `4409202744493607168`, `4409339564973024000`, and `4408522284236062592`. Their novelty status remains `insufficiently_checked`; the missing unrestricted inventory cannot be replaced by the targeted catalogue checks in their earlier studies. No novelty claim follows from these retries. No further retry is scheduled after the repeated service failures.

The scientific states are unchanged: the first two remain `unresolved`; Gaia DR3 `4408522284236062592` remains `independently_supported` by the already recorded ATLAS result. Independent support does not resolve the incomplete novelty check.

## Not verified

No unrestricted VizieR all-catalogue response completed for any of these objects. This recheck does not establish that a candidate is absent from the literature or catalogues, and no catalogue submission was made.
