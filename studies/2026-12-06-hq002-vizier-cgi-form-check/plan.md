# VizieR current CGI global-position form check for HQ-002

- Date: 2026-12-06 UTC.
- Mode: one-request exploratory route check. The preceding planned ASU-TSV URL on `/viz-bin/` returned HTTP 404. The current official CDS-hosted VizieR form is documented at `/cgi-bin/VizieR`; this request tests that distinct route. No older failed URL or mirror is repeated.
- Target: Gaia DR3 `4408609661049194368` / `ZTFDR-430213100003325`, J2000 position `(245.35913871°, +0.81249434°)`, radius `5 arcsec`.
- Query: one HTTPS GET to `https://vizier.cds.unistra.fr/cgi-bin/VizieR` with a global position search (no `-source`), `-c.rs=5`, `-out.max=9999` per table, and `_r` requested. The form returns HTML. It is a route-feasibility test only; no candidate novelty change can follow from an intact page alone.
- Request budget: one request, 75-second timeout, at most 32 MiB. No retry, fallback host, or second request. Stop on HTTP error, timeout, cap, incomplete HTML, or service/truncation marker.
- Retention: discard the body after in-memory checks. Record only Gaia DR3 ID, endpoint path, query hash, timestamp, HTTP/content-type, elapsed time, bytes, full-body SHA-256 if EOF was reached, HTML termination, generic error/truncation indicators, and a completion boolean. Do not write or print catalogue names, titles, rows, coordinates in a URL, or the response body.
- Interpretation: an intact page shows only that the current CGI route returned an untruncated HTML document under the cap. It does not establish that all catalogues completed or whether any catalogue entry is a prior variability report. A separate plan and terms-aware interpretation would still be required before changing novelty status.
- Source: official CDS-hosted current VizieR form: `https://vizier.cds.unistra.fr/cgi-bin/VizieR`; official help describes global position search across all or selected catalogues and per-table output limits.
