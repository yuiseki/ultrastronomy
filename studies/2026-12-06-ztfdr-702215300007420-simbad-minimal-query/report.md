# One corrected SIMBAD query for p663 survivor ZTFDR-702215300007420

The single CSV TAP request to the IDIA mirror returned HTTP 200 and one source within 15 arcsec: `Gaia DR2 204707384100581888`, object type `*`, offset 0.018 arcsec. This corroborates the Gaia DR3 positional match `204707384100581888` reported by the separate metadata query. SIMBAD returned no variability type or period in this limited query; the match does not independently validate the 4.4305 d ZTF signal.

The previous HTTP 400 requests were not retried. This attempt removed the unverified `bibcode` selection and used the documented CSV format; the earlier failure's cause is still not proven. Raw response data were discarded after recording its SHA-256 and the compact positional result. VizieR remains unqueried due the prior rate-limit notice, so overall novelty is still `insufficiently_checked`. Scientific support remains `unresolved`; no ATLAS request or state transition occurred.

The one-attempt plan and script were committed as `6dadaa0` before the query. Machine-readable evidence is in [`evidence/simbad-query.json`](evidence/simbad-query.json).
