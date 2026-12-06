# Gaia DR3 variability-flag cross-check for ATLAS-supported candidates

## Question

Among the six Gaia DR3 sources whose existing, pre-registered ATLAS studies report `independently_supported`, which are already marked `VARIABLE` in the Gaia DR3 main-source catalogue?

This is a targeted prior-classification check to prioritize follow-up. A negative Gaia match does not establish that a source is unknown: the six sources remain subject to the required VSX, SIMBAD, complete VizieR all-catalogue, and literature checks. No candidate state or external-registration state changes in this study.

## Fixed sample and request

The sample is fixed from `studies/atlas-job-queue.json` at commit `997a722`, selecting exactly the six jobs with verdict `independently_supported`. Gaia DR3 source IDs:

`4408556953212027520`, `4408609661049194368`, `4408522284236062592`, `4409349323138564352`, `4281707018268524928`, `2828937044813337216`.

Submit exactly one anonymous synchronous TAP query to the official ESA Gaia Archive endpoint `https://gea.esac.esa.int/tap-server/tap/sync`:

```sql
SELECT source_id, phot_variable_flag
FROM gaiadr3.gaia_source
WHERE source_id IN (...the six IDs above...)
```

The request has a 45-second timeout, a 1 MiB response limit, and no retries or asynchronous fallback. Run the query under `MemoryMax=8G`, `MemorySwapMax=0`, `CPUQuota=400%`. Retain only the six requested identifiers and returned `phot_variable_flag` values, response HTTP status, byte count, SHA-256, request time, and parse outcome. Do not retain the raw CSV or other Gaia columns.

## Locked interpretation

The query is complete only if it returns HTTP 200, a complete CSV under the byte limit, exactly one row per requested source ID, no unrequested IDs, and only recognized nonempty Gaia DR3 flag values. Missing rows, parse errors, request errors, or duplicate rows are incomplete.

`VARIABLE` means the source is represented in Gaia DR3 variability products according to the Gaia DR3 data model. Any such source is deprioritized for a claim of novelty. `NOT_AVAILABLE` only means the Gaia DR3 main-source flag does not identify it as variable; it is not evidence of absence from other catalogues or literature. Preserve all original discovery and ATLAS histories and keep all six novelty states unchanged.

## Source and data terms

Gaia DR3 data model: `phot_variable_flag` is set to `VARIABLE` when a source occurs in one of the `vari_*` tables, with an exception for the `vari_summary` table; otherwise the field is `NOT_AVAILABLE`. Gaia DR3 documentation: <https://gea.esac.esa.int/archive/documentation/GDR3/Data_analysis/chap_cu7var/sec_cu7var_dataproducts.html>. Gaia data are distributed under CC BY-NC 3.0 IGO and require the credit line “ESA, Gaia DPAC”; see `docs/data-terms.md` and <https://www.cosmos.esa.int/web/gaia-users/license>. The study stores only the small requested flag subset and provenance, not the response body.
