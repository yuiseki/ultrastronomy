# VizieR all-catalogue recheck: report

Plan: `plan.md`, committed in b0cafd3 before any query of this study was sent. Evidence: `evidence/vizier-allcatalogue.json`, written by `reproduce.py` and summarised by `summarize.py`. Raw responses stay out of the repository (`raw/` is ignored), as the plan says.

## Result

The stage 1 search, an unrestricted 5" cone over all VizieR catalogues, did not complete for any of the three objects. Under the plan's status rule all three are `insufficiently_checked`.

| Gaia DR3 | ZTF r light curve | Completed | Novelty |
|---|---|---|---|
| 4408522284236062592 (HQ-003) | ZTFDR-430213100004619 | no | `insufficiently_checked` |
| 4409339564973024000 | ZTFDR-430212200004571 | no | `insufficiently_checked` |
| 4409202744493607168 | ZTFDR-430211200007048 | no | `insufficiently_checked` |

Stage 2 did not run: the plan runs it only after stage 1 completes.

## What was computed

From 2026-12-02 02:35 to 04:52 UTC: six mirrors, three rounds, three objects, 54 attempts, one at a time, each with a 300 s limit. Every attempt failed:

- `vizier.cds.unistra.fr`: HTTP 404, "page currently unavailable". A named-table query at an unrelated position got the same answer, so the service on that host was down.
- `vizier.cfa.harvard.edu`: HTTP 200, then the connection was cut after about 120 s, once after a 909 KB body without its closing tag.
- `vizier.iucaa.in`, `vizier.nao.ac.jp`: connection timed out.
- `vizier.china-vo.org`: connection refused.
- `vizier.idia.ac.za`: HTTP 200 for about 180 s, then the stream ended inside a table, at the same byte in all three rounds for each object. That repeats exactly, which suggests a limit on the server side rather than load. This is an inference.

Positions are the epoch-2000 positions recorded by each object's novelty study (Gaia DR3 propagated with proper motion), as the plan fixes.

## What the partial responses do and do not show

The partial responses are recorded per file (catalogues the server examined, tables complete before the cut, tables with rows) and are not counted as a search. In the tables that did arrive, no table reported variability, a period or a variability class for any of the three. That does not support novelty: every cut came before the `J/` journal tables, where published periods would be, so none of those arrived. The only table matching the plan's variability words was II/328/allwise, whose `var` flag is `11nn` for all three objects; that flag is not a report of variability.

Mirrors reported different numbers of examined catalogues for the same position (for Gaia DR3 4409202744493607168: CfA 113, IDIA 269). The mirrors do not hold the same catalogue set, so a search that completes on one mirror is not the same search as on another. A later plan should name the mirror whose result counts.

## Not checked

- Whether any of the three stars has a prior period or classification in a catalogue that did not arrive. This is exactly the open question.
- HQ-002 (Gaia DR3 4408609661049194368) and HQ-004 (Gaia DR3 4409349323138564352): their novelty studies report a completed all-catalogue search (36 and 38 tables). This study did not repeat those searches.

## What would complete the search

A new plan, written before it runs: list the catalogues covering each position first, then query them in batches by name on one named mirror, and count the search as complete when every listed catalogue answered. That plan is not written here.

## Consequences recorded elsewhere

- `HUMAN_QUEUE.md`: the novelty of HQ-003 reads `insufficiently_checked`. The VSX submission is unchanged; whether to tell the moderators is the submitter's decision.
- `studies/LEDGER_ISSUES.md`, issue 1: stays open, with this study as its latest attempt.
- No ATLAS request may be based on a novelty claim for these three (`docs/research-workflow.md`, "ATLAS forced photometry"). Their ATLAS tasks were already sent before this rule; that is recorded in issue 1.
