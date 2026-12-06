# Targeted novelty screen for p661 survivor

## Target and known measurement

Screen only `ZTFDR-702211200046320` at RA 70.3076935°, Dec +42.1845245°, with the locked exploratory ZTF period 0.888228 d. Its r/g period agreement is local evidence from the same survey, not independent validation. This plan is targeted and post-selection.

## One bounded request per source

1. Query the AAVSO VSX API once at 60 arcsec.
2. Query the CfA SIMBAD TAP mirror once at 15 arcsec.
3. Query the CfA Harvard VizieR mirror once for its unrestricted 5-arcsec all-catalogue cone inventory (`-source` omitted).
4. Query the official Gaia DR3 TAP archive once at the same 5-arcsec cone for source identity, `phot_variable_flag`, and epoch-photometry availability only.

CDS documentation currently lists CfA Harvard among VizieR mirrors, while warning that large catalogues are not available on every mirror: <https://vizier.u-strasbg.fr/>. Thus a returned catalogue match can establish prior catalogue information, but a zero-row result from this mirror alone will **not** establish complete all-catalogue absence. Do not set novelty to `not_found_in_searched_catalogues` unless the required full VizieR coverage is independently established. The known CDS service incident and past VizieR failures are documented in `studies/LEDGER_ISSUES.md`; this plan makes one attempt per named route and does not retry failures.

## Locked handling

- Preserve response status, retrieval time, query parameters and response SHA-256. Do not commit raw service responses or unrelated catalogue rows.
- If VSX, SIMBAD or VizieR returns a plausible positional match, record the catalogue name, identifier, offset and classification needed to identify prior work; retain ambiguity explicitly.
- If no match is returned, keep overall novelty `insufficiently_checked` because the VizieR mirror's catalogue coverage may be incomplete and literature has not been searched.
- Do not modify scientific support from catalogue metadata. Gaia's variable flag is prior automated classification, not recovery of the 0.888228 d period.
- No time-series products are requested in this study; no ATLAS job is allowed here. Any later independent photometric follow-up needs a separate pre-data plan and only becomes eligible after novelty checks pass.

## Reproducibility

Commit this plan and `screen.py` before any network request. Make only the four fixed-coordinate requests, each with one bounded timeout and no retry. Record errors without substituting default results. Keep scientific support, novelty, registration and human queue states separate in the report and candidate history.
