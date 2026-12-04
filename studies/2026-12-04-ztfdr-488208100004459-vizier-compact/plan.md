# Plan: compact unrestricted VizieR recheck for ZTFDR-488208100004459

Date: 2026-12-04. Commit this plan and its code before the next catalogue query.

## Motivation and object

The p089 object `ZTFDR-488208100004459` (Gaia DR3 `4281299541833974016`) remains `insufficiently_checked`. The first unrestricted VizieR attempt returned only a truncated 1.32 MB response from IDIA; the other five mirrors returned an HTTP error, a truncated body, a timeout, or a refused connection. The full attempt record is in `studies/2026-12-04-ztfdr-488208100004459-vizier-recheck/evidence/vizier-allcatalogue.json`.

This repeat retains the same 5-arcsecond unrestricted all-catalogue cone, coordinates, unlimited row count, and completion criteria. To reduce response size, request table data without column descriptions using `-out.meta=hu`. The official VizieR ASU documentation defines `-out.meta` as controlling additional column metadata; `D` adds descriptions and may be removed while retaining column names and units ([VizieR ASU summary](https://vizier.cds.unistra.fr/doc/asu-summary.htx)). No `-source` or keyword filter is used, so the catalogue inventory remains unrestricted.

## Query and checks

Use the Gaia DR3 epoch-2000 position `(285.8438339°, +4.3296794°)`, Gaia DR3 source `4281299541833974016`, and query the six public mirrors sequentially in the order in `reproduce.py`. One request per mirror, 180-second wall limit and 15-second pauses; stop at the first completed response. Keep `-out.max=unlimited` and `_r`, add only `-out.meta=hu` to the earlier query. For returned tables flagged by the fixed variability-name/column rules in the script, request complete table rows once from the same mirror, also with compact column metadata.

A response counts only if it is HTTP 200, a complete VOTable with no error, overflow, timeout or truncation indicators, and includes the Gaia source row in `I/355/gaiadr3`. The full response and metadata must parse; a cut body remains a failed query. If no mirror completes, novelty stays `insufficiently_checked`. If one completes, inspect all returned catalogue tables and the full rows for every table flagged by the fixed variability rules before assigning the VizieR component status. A positive report is named; a completed search with no prior variability record may update the VizieR component to `not_found_in_searched_catalogues`.

No independent survey data, ATLAS request, catalogue submission, or external message is part of this study.
