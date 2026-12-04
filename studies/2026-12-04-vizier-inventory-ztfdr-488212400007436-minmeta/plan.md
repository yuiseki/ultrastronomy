# Compact VizieR inventory retry: `ZTFDR-488212400007436`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory follow-up. The p122 result and failed full-response attempts are known; this is an explicitly non-blind retry of catalogue novelty only.
- **Target:** ZTF DR24 object `ZTFDR-488212400007436`, RA `286.0047607°`, Dec `+5.1626534°`; Gaia DR3 `4281506529206418944`.
- **Question:** Does a compact-output, unrestricted VizieR all-catalogue cone query within `5"` complete, and does it return a relevant prior variability record?
- **Prior attempts:** The original and three mirror responses were incomplete or unavailable; the evidence and exact errors are in `studies/2026-12-04-vizier-recheck-ztfdr-488212400007436/`.
- **Query:** Same 5-arcsecond unrestricted all-catalogue VOTable search and `-out.max=3`; add only `-meta=0`, which VizieR documents as returning minimal columns, to reduce per-table metadata. Use the official IDIA mirror first and the CfA mirror as fallback. See [VizieR HTTP parameter help](https://vizier.cfa.harvard.edu/vizier/vizHelp/args.htx).
- **Completion rule:** Only a fully downloaded, parseable VOTable with no error or overflow query status counts as complete. Record response byte count, SHA-256, mirror, table names and matching rows. Partial or unavailable responses remain insufficient.
- **State rule:** Any catalogue match relevant to prior variability or a reported period updates only novelty status to the matching prior-report status. A completed search with no such record may update novelty to `not_found_in_searched_catalogues`; this is not a discovery claim. No result here changes scientific support or external registration.
- **Next-action gate:** ATLAS remains blocked unless and until the all-catalogue novelty check completes. Any ATLAS validation also needs its own committed validation plan before the data is read.
- **External actions:** Read-only public catalogue requests; no submissions or account actions.

This plan is committed before the compact-output query.
