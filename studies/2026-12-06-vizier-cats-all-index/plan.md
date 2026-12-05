# VizieR static `cats.all` catalogue-index feasibility check

**Mode:** one-request exploratory metadata-route check. This is not a candidate search and cannot change any novelty state.

## Motivation and source

The candidate all-catalogue requests and two metadata routes documented in prior studies timed out or returned incomplete VOTables. Do not repeat those endpoints. Official CDS catalogue-format documentation describes a static flat-text `cats.all` catalogue list, historically distributed as `ftp://cdsarc.u-strasbg.fr/pub/cats/cats.all`. This study tests one current HTTPS archive endpoint for that distinct static index: `https://cdsarc.cds.unistra.fr/ftp/cats/cats.all`.

## Fixed request budget and handling

- Make exactly one unauthenticated HTTPS GET with a 60-second timeout and no retry, fallback host, redirect follow-up, or candidate coordinates.
- Read at most 16 MiB plus one byte. If the response exceeds the cap, stop and record only that fact.
- For a 200 response within the cap, parse only aggregate line counts and identifier-format counts in memory. Do not write the response, catalogue identifiers, titles, row text, or parsed inventory to disk or Git.
- Record endpoint, request UTC, status or error class, response byte count and SHA-256, parse result, line count and aggregate counts only. Do not modify the candidate ledger or state.

## Stop rule and interpretation

A successful download and parse shows only that this static index route is available in this runtime. It does not show that the list includes every VizieR table, that its metadata are current, that every listed catalogue is searchable by TAP, or that a target is absent from any catalogue. Any candidate search based on a catalogue subset requires a separate plan, source-level relevance criteria, and explicit limits; this study makes no such query.

CDS documentation lists the `cats.all` file under the catalogue-file formats: <https://vizier.cds.unistra.fr/vizier/doc/catstd.pdf>. Its catalogue metadata reuse limitations are recorded in `docs/data-terms.md`.
