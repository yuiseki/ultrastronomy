# Bounded VizieR catalogue-batch follow-up for HQ-005

## Purpose and status

This is a prospective, candidate-specific follow-up for Gaia DR3 `2828937044813337216` (`ZTFDR-598204100004979`, HQ-005). The object has independent ATLAS o-band support, while its historical unrestricted VizieR response is incomplete. The existing p251 record and its cached response are not reinterpreted by this plan.

The question is whether a complete VizieR all-catalogue search can be made auditable by first obtaining an authoritative catalogue inventory and then querying the candidate cone in bounded batches. This plan does not loosen the novelty gate. A failed or incomplete pilot leaves novelty `insufficiently_checked`.

The official VizieR status page, checked 2026-12-06, still reports degraded access during the Strasbourg incident. Therefore **no network request is authorized by this plan while that status remains unchanged**. The prior errors are not retried.

## Frozen target and inputs

- Gaia DR3 source: `2828937044813337216`.
- ZTF DR24 source: `ZTFDR-598204100004979`.
- Position (J2000): `(344.461175°, +16.554323°)`.
- Cone radius: `5 arcsec`, matching the project's novelty rule.
- Existing assessment: `studies/2026-12-06-vizier-novelty-cache-audit/`; the p251 unrestricted response is cached at `studies/2026-12-05-hats-n5-5025-p251/evidence/external-cache.json` under `vizinv5:598204100004979`. It includes truncation and error status markers and is not complete evidence.

## Execution gates and bounded procedure

1. Recheck the official VizieR status page. If the incident or degraded-service notice remains, stop without a request and record the date and status source.
2. After the notice clears, retrieve the complete catalogue/table inventory and the available mirror-coverage metadata once. Save only permitted metadata, with endpoint, UTC time, response hash, and source terms. If the inventory response is incomplete, or if catalogue coverage cannot be reconciled across mirrors, stop.
3. Derive the set of searchable catalogue table IDs whose documented footprints can intersect the 5-arcsecond cone. Freeze that set, its count, and a hash before candidate queries. An unknown or unsearchable table prevents an all-catalogue conclusion.
4. Query only this one target, grouped in stable batches of at most 25 table IDs. Use a per-table output limit of 100 rows. Parse the entire VOTable, including every nested `INFO`/`QUERY_STATUS`, each returned resource/table ID, and any truncation/error marker. Check that requested and accounted-for table IDs match under the service's documented zero-row behavior.
5. Use one supported mirror per batch when it covers every requested catalogue. If coverage requires another mirror, record the per-catalogue routing. Use at most 32 catalogue-query requests in total, with no automatic retries. A failed batch may be split once into smaller batches only if this remains under the cap and the service failure is not the same documented incident; otherwise stop.
6. A known Gaia DR3 table query in the frozen batch set is the positive control. It must return the expected source or a documented complete zero-row result consistent with the existing targeted Gaia record. This control validates request execution, not the candidate's novelty.

## Completion rule

The all-catalogue component is complete only if the inventory itself is complete, every catalogue whose footprint can intersect the cone is proven covered, every batch completes without HTTP error, `OVERFLOW`, nested error, truncation, or unaccounted table ID, and the positive control behaves as planned. Any failed condition is a negative feasibility result, not evidence that no prior record exists.

Only a fully completed search with no relevant variability record, together with the project's separate completed VSX and SIMBAD checks, may support `not_found_in_searched_catalogues`. Any prior period or variability record is reported with its table and citation; scientific support, external registration, and human-queue state remain separate. This plan does not authorize ATLAS requests, VSX submission, or candidate-state changes.

## Resource and provenance limits

- One candidate only; no bulk download of catalogue rows.
- At most one inventory request and 32 catalogue-query requests; no retry loop.
- Stop on service degradation, incomplete catalogue inventory, unknown mirror coverage, any unhandled parser status, or response truncation.
- Keep raw response bodies out of Git unless the source terms explicitly permit redistribution. Record hashes, retrieval time, query parameters, response status, and derived match counts instead.
- No candidate data have been requested under this plan. Any future execution and result will be recorded separately after this plan is committed.
