# VizieR novelty recheck: `ZTFDR-488212400007436`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory follow-up. The p122 ZTF result, Gaia match and failed VizieR response were already read before this plan; this study does not treat those data as blind.
- **Target:** ZTF DR24 object `ZTFDR-488212400007436`, RA `286.0047607°`, Dec `+5.1626534°`; Gaia DR3 source `4281506529206418944` at `0.111"` in the existing p122 evidence.
- **Question:** Can an unrestricted VizieR all-catalogue cone search within `5"` complete for this position, and does any returned record identify prior variable-star classification or a reported period?
- **Prior searches:** p122 live VSX (`60"`) and SIMBAD (`15"`) returned no matches. Its targeted VizieR queries had no matching rows in the selected variability tables. Its unrestricted VizieR VOTable query failed with `IncompleteRead` after `867987` bytes, so catalogue novelty remains `insufficiently_checked`.
- **Procedure:** Repeat the same unrestricted `5"` VOTable query against an official VizieR mirror, record the full response, final VOTable query status, returned table names and relevant rows. A response counts as complete only if it parses as a complete VOTable with no `QUERY_STATUS=ERROR`; partial content or a timeout remains a failed check.
- **State rule:** A complete query with no prior report may change only the catalogue-novelty assessment to `not_found_in_searched_catalogues`; any relevant prior record changes it to the matching prior-report status. Failure leaves it `insufficiently_checked`. No classification as new, discovery or independent support is made here.
- **Next action gate:** No ATLAS request is part of this plan. ATLAS follow-up requires completed novelty checks, a separate committed validation plan and the repository's normal request conditions.
- **External actions:** Read-only catalogue query only; no submissions or account actions.

This plan is committed before retrying the VizieR all-catalogue query.
