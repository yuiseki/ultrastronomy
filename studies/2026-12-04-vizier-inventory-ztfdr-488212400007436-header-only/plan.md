# Header-only VizieR inventory retry: `ZTFDR-488212400007436`

- **Date:** `2026-12-04`.
- **Mode:** Exploratory catalogue follow-up. The target and all prior failed responses are known; this is a non-blind retry of the novelty check only.
- **Target:** ZTF DR24 `ZTFDR-488212400007436`, RA `286.0047607°`, Dec `+5.1626534°`; Gaia DR3 `4281506529206418944`.
- **Question:** Can the same unrestricted all-catalogue `5"` VizieR VOTable query complete when column descriptions and units are omitted, and does it return a prior variability record?
- **Prior attempts:** The original response and compact-metadata retries are recorded in the sibling p122 VizieR recheck studies. They failed to produce a complete VOTable.
- **Query:** Keep position, radius, all-catalogue scope, and `-out.max=3` unchanged. Set `-out.meta=h` to retain column headings while omitting units and column descriptions, using the IDIA mirror first and CfA as fallback. This changes presentation size, not catalogue selection. The parameter is documented in VizieR's batch query help: https://vizier.cfa.harvard.edu/vizier/doc/vizquery.htx.
- **Completion rule:** Require HTTP 200 plus a parseable full VOTable and a non-error/non-overflow `QUERY_STATUS`; save the response, table names, byte count and SHA-256. Otherwise novelty remains `insufficiently_checked`.
- **State rule:** A complete query may update the catalogue-novelty state based on actual rows; no result here establishes independent support, discovery or external registration.
- **Next-action gate:** ATLAS remains blocked while all-catalogue novelty is incomplete and requires a separate committed validation plan even if eligible later.
- **External actions:** Read-only public catalogue query only.

This plan is committed before the header-only query.
