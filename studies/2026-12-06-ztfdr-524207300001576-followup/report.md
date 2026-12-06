# Follow-up of HATS p694 survivor `ZTFDR-524207300001576`

## Result

The follow-up plan was committed in `7cadd80`; the bounded one-shot query script was committed in `97470ab` before the requests. This was a follow-up of a preselected ZTF survivor, not a blind confirmation.

The Gaia DR3 TAP query completed with HTTP 200 and returned one source within 30 arcsec. Gaia DR3 `3913244557081247744` is 0.0576 arcsec from the fixed ZTF coordinate. Its reported G magnitude is 15.5983, parallax 5.6795 mas, proper motions −16.0491 and −4.8390 mas/year, RUWE 1.6869, and `phot_variable_flag=NOT_AVAILABLE`. This is a close positional match, but Gaia's variability field provides no classification or period evidence. The query and response hashes and the minimal retained row are in `evidence/catalog-checks.json`.

The one-shot VSX request returned HTTP 200 but the 17-byte body was not accepted by the committed JSON parser. The body was discarded and is not available for diagnosis; no retry was made. No VSX match count can be inferred. The SIMBAD TAP request timed out after 45 seconds; no match count can be inferred. The MAST TESSCut sector request returned HTTP 200, but the response was not accepted by the committed parser. Its body was also discarded; no coverage conclusion or cutout request follows from it. The one-request limit was respected, so these endpoints were not retried.

Consequently, this study obtained no independent time-series period recovery. No TESSCut product was requested, and no ATLAS task was queued. VizieR's unrestricted all-catalogue requirement remains incomplete. The candidate's scientific support remains `unresolved`, novelty remains `insufficiently_checked`, external registration remains `not_submitted`, and no human action has been prepared. This is not counted as an unknown-object discovery.

## Record correction and limits

The p694 `discovery-summary.json` also says `external_registration_status=not_registered_in_vsx_simbad`, although its offline VSX and SIMBAD checks were skipped (`ok=false`). That label is unsupported and must not be read as evidence of non-registration. The p694 historical result is preserved; the discrepancy is recorded as an open item in `studies/LEDGER_ISSUES.md`.

The Gaia row comes from Gaia DR3, distributed under CC BY-NC 3.0 IGO; credit: **ESA, Gaia DPAC**. It only supports the positional association stated above. Neither the catalogue row nor the ZTF g-band recurrence is independent time-series confirmation. SIMBAD is governed by ODbL and, if its data are used in a publication, requires the appropriate source acknowledgement including “CDS/SIMBAD”. No SIMBAD row was obtained here.
