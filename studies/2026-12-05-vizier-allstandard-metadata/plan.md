# Bounded VizieR ALLSTANDARD metadata route check

- Date: 2026-12-05 UTC.
- Mode: metadata-route feasibility only; no candidate coordinates or identifiers are submitted and no candidate state can change.
- Rationale: the single TAP `TAP_SCHEMA.columns` POST timed out. The official TAPVizieR documentation describes a distinct static `tables/ALLSTANDARD` schema route (about 3.5 MB), which is a bounded alternative to issuing another synchronous SQL query: https://tapvizier1.cds.unistra.fr/adql/about.html
- Request: one HTTPS GET to `https://tapvizier.cds.unistra.fr/TAPVizieR/tap/tables/ALLSTANDARD`, timeout 60 seconds. Read at most 5 MiB in memory; abort if the response exceeds that limit. No retry, mirror, or fallback.
- Retention: do not write or print the response body or any table/column identifiers. If the response is well-formed XML and under the byte cap, count table records and tables that expose both RA-like and Dec-like coordinate columns in memory. Record only request URL, timestamp, elapsed seconds, status, content type, byte count, response SHA-256, parse/completeness indicators, and aggregate counts. No catalogue or candidate source rows are requested.
- Interpretation: the route name explicitly scopes this check to `ALLSTANDARD`; its success would not establish an exhaustive inventory of every VizieR table/catalogue or the absence of a candidate from any catalogue. An incomplete, over-limit, or malformed response yields no inventory. Candidate novelty remains incomplete.
- Stop rule: one request only; stop on timeout, non-2xx status, over-limit response, or malformed XML. Do not repeat this route without a new, specifically justified method.
