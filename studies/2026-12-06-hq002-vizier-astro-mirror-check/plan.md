# VizieR alternate mirror route check for HQ-002

- Date: 2026-12-06 UTC.
- Mode: one-request exploratory route feasibility check. Earlier bounded requests to the CDS host returned HTTP 404 from both `/viz-bin/asu-tsv` and `/cgi-bin/VizieR`. A distinct VizieR mirror host appeared in current VizieR search results and was not among the six hosts in the 2026-12-02 audit. This tests one conventional CGI route on that host only.
- Target: Gaia DR3 `4408609661049194368` / `ZTFDR-430213100003325`, J2000 position `(245.35913871°, +0.81249434°)`, radius `5 arcsec`.
- Query: one HTTPS GET to `https://vizier.astro.unistra.fr/viz-bin/VizieR` with a global position search (no `-source`), `-c.rs=5`, `-out.max=9999` per table, and `_r` requested. This is not a catalogue inventory until the response is examined and shown complete.
- Request budget: one request, 75-second timeout, at most 32 MiB. No retry or alternate endpoint. Stop on HTTP error, timeout, cap, incomplete response, or generic service/truncation marker.
- Retention: discard response body after in-memory checks. Record request hash, time, HTTP/content type, elapsed time, byte count, body SHA-256 only at EOF, termination and generic error indicators. Do not retain catalogue names, row contents, coordinates in a URL, or body.
- Interpretation: a complete HTTP response is only route feasibility. Candidate novelty remains `insufficiently_checked` unless every catalogue result can later be established complete and interpreted under a separate plan.
- Source for host selection: current VizieR mirror landing page, `https://vizier.astro.unistra.fr/`.
