# Exploratory retry: VizieR catalogue inventory for six ZTF candidates

- **Designed:** 2026-12-04, after the first inventory study had already issued metadata requests. This is exploratory and cannot be represented as a fully preregistered novelty check.
- **Why a separate study:** the original plan is immutable after data access. Its first `-meta=all` response for `ZTFDR-702214200019481` ended with `IncompleteRead (429716 bytes read)` after three attempts. The second object's request was interrupted during response reading (exit 130). The original log, exit file, and partial evidence are retained with that study.
- **Question:** Can VizieR's less verbose `-meta` mode return a complete catalogue/table inventory for these six already-screened candidates, followed by complete named-table cone queries?
- **Mirror:** `vizier.cfa.harvard.edu`, held fixed. Queries use the ASU VOTable endpoint, J2000 5-arcsecond cones, and the Gaia DR3 positions at epoch 2000 propagated from already-recorded Gaia DR3 coordinates and proper motions.
- **Prior observations disclosed:** the candidate identities, positions, and periods are listed in the original plan. The first full-metadata response failed after transferring 429716 bytes; the second full-metadata query was stopped while reading. No complete catalogue inventory or named-table rows were obtained for either object. Those failures motivate trying the smaller metadata response.

## Targets

Use the same six Gaia DR3 / ZTF DR24 object pairs, positions, and periods in `../2026-12-04-vizier-candidate-inventory/plan.md`. No targets or positions are selected based on the partial metadata response.

## Procedure

1. Request VizieR `-meta` (without `all`) and `-meta.max=unlimited` for each target. The raw response and each attempt's status/error are retained outside the repository; the committed evidence contains catalogue IDs, response hashes, and errors.
2. For every catalogue ID returned, query the named table individually at the same position, with all columns and unlimited rows. Save per-table response status, hash, schema, and relevant rows.
3. Query sequentially with a one-second pause. Each request has a 60-second timeout, at most three attempts, and 10 seconds between retries. Stop after three failed attempts for a request; do not replace the inventory with keyword-selected catalogues.
4. Execute with `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% --`.

## Interpretation

An object's inventory remains incomplete unless metadata returns a complete successful VOTable including `I/355/gaiadr3`, all returned tables have complete successful responses, and the named Gaia table contains that exact source ID. Any failure means `insufficiently_checked`. This exploratory retry can document coverage and matches, but because its method follows observed failures it is not a blind, preregistered novelty assessment. VSX and SIMBAD outcomes remain those already recorded in the source patches. No ATLAS requests are part of this study.

## Outputs

- `reproduce.py`: resumable sequential query script.
- `evidence/prior-attempt.json`: untouched evidence from the failed original method.
- `evidence/vizier-inventory.json`: retry progress and results.
- `report.md`: reviewed outcomes and limitations.
