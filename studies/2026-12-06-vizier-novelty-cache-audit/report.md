# Post-hoc audit of VizieR inventory completion for priority candidates

## Result

None of the 11 Gaia/ZTF objects currently listed as novelty-priority candidates has a verified complete unrestricted VizieR response in the records reviewed. The priority cohort comprises ten objects from p006, p007, p010, p011, p013, p135, p146, p238, and p251, plus `ZTFDR-841207100003497` from p520. The nine first studies contain 13 cached inventory response entries; all 13 fail the committed completion rule. p520's separate audit had already found its response incomplete. Thus the all-catalogue component is incomplete for **11/11** priority objects; this does not show that a prior variable-star report exists.

The fixed cache audit examined ten study directories and 16 unrestricted-inventory entries. Nine directories were sources for the priority cohort. The extra p004 directory was retained as a legacy diagnostic control; it is outside the current priority cohort. Across all 16 entries, zero passed the completion rule. The exact response counts, HTTP statuses, body hashes, parsed status sequences, error markers, and truncation markers are in [`evidence/completion-audit.json`](evidence/completion-audit.json). No response body, catalogue identifier, title, or row was copied into this audit.

| Source study | Priority candidate(s) | Inventory entries | Outcome |
|---|---|---:|---|
| p004 (legacy control) | outside current cohort | 3 | Two contain `QUERY_STATUS=ERROR`; one has no response body |
| p006 | `ZTFDR-430213100003325`, `ZTFDR-482203300018724` | 2 | Both contain `OVERFLOW` and `ERROR` statuses |
| p007 | `ZTFDR-430213100004619` (HQ-003) | 1 | No usable response body/status; independently documented as incomplete |
| p010 | `ZTFDR-430212200004362` | 2 | `OVERFLOW` and `ERROR` statuses |
| p011 | `ZTFDR-430212200004571` | 2 | `OVERFLOW` and `ERROR` statuses |
| p013 | `ZTFDR-430211200007048` | 2 | `OVERFLOW` and `ERROR` statuses |
| p135 | `ZTFDR-488212100018457` | 1 | `OVERFLOW` and `ERROR` statuses |
| p146 | `ZTFDR-488212400034592` | 1 | `OVERFLOW` and `ERROR` statuses |
| p238 | `ZTFDR-598208400012345` | 1 | `OVERFLOW` and `ERROR` statuses |
| p251 | `ZTFDR-598204100004979` | 1 | `OVERFLOW` and `ERROR` statuses |
| p520 (prior audit) | `ZTFDR-841207100003497` | 1 | `OVERFLOW` and nested `ERROR`; see [p520 audit](../2026-12-06-p520-vizier-audit/report.md) |

## Interpretation and actions

The earlier candidate records that say `not_found_in_searched_catalogues` preserve what the old workflow recorded; this post-hoc result does not erase or rewrite that history. For the current assessment, those phrases cannot establish absence from all VizieR catalogues. Targeted catalogue, VSX, and SIMBAD checks retain their narrower scope. Independent ATLAS support is a separate axis and is unchanged—for example, p146 and p251 remain scientifically supported in their respective ATLAS records, but their novelty is not established by these all-catalogue responses.

The p251 candidate is Gaia DR3 `2828937044813337216`: its ATLAS o-band blind period supports repeatable variability under the committed criterion, while its VizieR inventory response does not support novelty completion. Its human queue item is therefore annotated to hold any novelty claim or dossier pending a successful inventory search. No ATLAS request, catalogue submission, or network call was made in this audit.

This is a local, post-hoc reliability audit over cached responses. It does not identify whether any candidate has a prior period in the catalogue universe; the completion defect prevents that conclusion. The repository's strict novelty gate remains unchanged. A future candidate-specific search needs a separately committed plan and a bounded alternative that can establish completion, or the candidate stays `insufficiently_checked`.
