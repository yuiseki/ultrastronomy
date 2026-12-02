# Plan: unrestricted VizieR all-catalogue 5" recheck of three objects

Date: 2026-12-02. Written and committed before any query in this study.

## Why

`studies/LEDGER_ISSUES.md` issue 1: the novelty checks of these three objects did not complete the unrestricted VizieR 5" cone search over all catalogues that `docs/research-workflow.md` ("Novelty checks and what they support") requires for `not_found_in_searched_catalogues`. The novelty reports record that the all-catalogue VOTable "timed out under CfA mirror load"; the HQ-003 dossier records HTTP 504 from `vizier.cfa.harvard.edu` on the blank-source query and replaced it with 20 keyword sweeps and 21 targeted tables. None of the `reproduce.py` scripts contains the all-catalogue query itself; all their VizieR calls go to `vizier.cfa.harvard.edu/viz-bin/asu-tsv` with a named `-source` and a 30 s timeout.

## Status of this study

Exploratory with respect to these objects: their periods were seen and they were flagged before this study. This plan fixes the query, the completion criterion and the status rule before this query's results are read. It does not make the objects' periods confirmatory.

## Objects and positions

Positions are copied from each novelty study's `evidence/novelty-validation.json`, key `j2000`. Those studies propagated the Gaia DR3 epoch-2016.0 position to epoch 2000.0 with the Gaia proper motion (linear, no parallax or radial-velocity terms) and used the epoch-2000 position for the non-Gaia catalogues. This study uses the same epoch-2000 positions, equinox J2000 (ICRS), because most VizieR catalogues give positions near that epoch. The shift is at most 0.39", small against 5".

| Object | Gaia DR3 | ZTF r OID | RA (deg, J2000 epoch) | Dec (deg) | shift 2016 to 2000 |
|---|---|---|---|---|---|
| HQ-003 | 4408522284236062592 | 430213100004619 | 244.89825842 | +0.71305731 | 0.1706" |
| - | 4409339564973024000 | 430212200004571 | 238.40151603 | -1.24458910 | 0.3946" |
| - | 4409202744493607168 | 430211200007048 | 240.25379219 | -1.36213421 | 0.1454" |

Source records: `studies/2026-12-01-ztfdr-430213100004619-novelty-validation/`, `studies/2026-12-01-ztfdr-430212200004571-novelty-validation/`, `studies/2026-12-01-ztfdr-430211200007048-novelty-validation/`. The HQ-003 dossier (`studies/2026-12-02-ztfdr-430213100004619-vsx-dossier/evidence/vizier-all-catalogue-search.json`) used the same position, `244.8982584+0.7130573`.

## Query

Stage 1, the all-catalogue search (one per object):

```
GET https://<mirror>/viz-bin/votable?-c=<ra> <dec>&-c.eq=J2000&-c.r=5&-c.u=arcsec&-out.add=_r&-out.max=unlimited&-sort=_r&-oc.form=d
```

No `-source`, no keyword: VizieR searches all catalogues with positions. Default columns plus `_r` (separation in arcsec from the given position). `-out.max=unlimited` removes the per-table row cap; in a 5" cone no table is expected to be large.

Mirrors, in this order: `vizier.cds.unistra.fr`, `vizier.cfa.harvard.edu`, `vizier.iucaa.in`, `vizier.china-vo.org`, `vizier.idia.ac.za`, `vizier.nao.ac.jp`.

Attempts: sequential, never parallel. One attempt per mirror per round, 15 s pause between attempts, at most 3 rounds, 120 s pause between rounds. Each attempt has a total wall-clock limit of 300 s (connect plus read). The first completed attempt ends the search for that object. The objects are queried one after another.

Stage 2, detail of variability tables (only after stage 1 completed for that object, on the same mirror): for each table flagged by the rule below, `-source=<table>&-out.all&-out.add=_r` in the same 5" cone, same timeout, up to 3 attempts. This is to read the full row values; it does not change the list of tables.

## What counts as completed

Stage 1 is completed for an object only if all hold:

1. HTTP 200 within the time limit;
2. the body parses as a VOTable and ends with `</VOTABLE>`;
3. no `INFO` element with `name="QUERY_STATUS"` and value `ERROR` or `OVERFLOW`, and no `INFO` text matching (case-insensitive) `timeout`, `time limit`, `truncat`, `overflow`, `too many`, `incomplete`, `error`, `aborted`; every `INFO` element is recorded verbatim, and if such a text is harmless that is a judgement written in the report, but the attempt still counts as not completed;
4. the table `I/355/gaiadr3` is in the response with a row whose `Source` is the object's Gaia DR3 id (a sanity check that the all-catalogue scan reached the large catalogues).

Otherwise the attempt failed, with the reason recorded. If no attempt completes, the search did not complete.

## Which tables concern variability

A returned table is flagged when its catalogue or table description, or any of its column names, descriptions or UCDs, matches (case-insensitive) one of: `variab`, `variable`, `period`, `light curve`, `lightcurve`, `amplitude`, `flare`, `rotation`, `eclips`, `RR Lyr`, `Cepheid`, `Mira`, `pulsat`, `var_flg`, `VarFlag`, `src.var`, `time.period`. Gaia DR3 `I/358/*` tables, `B/vsx/*` and `B/gcvs/*` are flagged by name. Flagged tables get stage 2.

## Status rule (per object)

A row in the 5" cone belongs to the object unless it carries a different Gaia source id, or is nearer to another Gaia DR3 source in the `I/355/gaiadr3` result for the cone than to the object. Rows not attributed to the object are listed but do not set the status.

A row reports variability if it gives, for the object, a period, a variability type or class, a variable/not-constant flag set by the catalogue's own definition (Gaia `VarFlag = VARIABLE`; AllWISE `var_flg` digit 6 to 9 in any band, per the Explanatory Supplement's "low-probability" to "most likely variable"), or an amplitude or variability index offered as a detection. A row that classifies the object as non-variable (for example `nonvar-star`) is listed but does not report variability.

- `prior_period_or_paper`: the search completed and a row reports a period, or a table from a paper (a `J/...` catalogue) reports the object as variable. The table is named.
- `prior_automated_classification`: the search completed and only automated flags or classes (survey pipelines, machine-learning classifiers, catalogue flags) report variability. The table is named.
- `not_found_in_searched_catalogues`: the search completed and no returned table reports variability, a period or a variability classification for the object.
- `insufficiently_checked`: the stage 1 search did not complete.

Where a row's reading is ambiguous, the more conservative status is used (not `not_found_in_searched_catalogues`), and the report says why. This status concerns the VizieR all-catalogue component; the workflow's other required searches (live VSX at 60", SIMBAD at 15") were run in the earlier studies and are not rerun here.

## Outputs

`reproduce.py` (standard library only, outputs relative to the study directory), `evidence/vizier-allcatalogue.json` (per object: URL and parameters, mirror, UTC time, every attempt and its outcome, completed true or false, the list of tables with row counts and minimum separation, and for flagged tables the matched row values), and `report.md` (what was computed, what is inferred, what was not checked). Raw responses are not committed. Queries are read-only, to public services only; nothing is submitted anywhere.
