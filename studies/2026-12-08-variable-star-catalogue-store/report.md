# Local store of published variable-star catalogues

- Date: 2026-12-07 to 08. Infrastructure, not a scientific test. Asked for by the maintainer: a reusable local base of variable-star catalogues for novelty checks, benchmarks and positive controls, starting with five catalogues, kept under `tmp/data/vizier/` with terms, source, schema, checksums and retrieval times recorded.
- Code: `src/ultrastronomy/catalogue_store.py` (tests `tests/test_catalogue_store.py`), `tools/catalogue_store.py` (`fetch`, `status`). Evidence: `evidence/store-status.json` (rows, chunks, verification and route per table; citation and terms per catalogue), `evidence/manifest.jsonl` (one line per stored file: route, URL, bytes, SHA-256, rows, recno range, columns, UTC time). No catalogue row is committed.

## Routes

The CDS official bulk distribution (`https://cdsarc.cds.unistra.fr/ftp/<catalogue>/`) answered 404 for every catalogue during the fetch; the CDS pages pointed to a mirror. The store tries that route first on every run and records the `ReadMe` (the CDS byte-by-byte schema, with record counts) when it is served. Until then every table came from the full-table export of the VizieR mirror at CfA (`asu-tsv`, all columns), in chunks of 200,000 consecutive `recno`; a chunk is accepted only if it holds exactly the rows asked for, and is kept as received (gzip). The VizieR column descriptions (`-meta.all`) are kept per catalogue as the schema. Fetching is resumable and idempotent; no file failed.

## Contents (2.38 GB, retrieved 2026-12-07T08:45Z to 15:22Z)

| Catalogue | Table | Rows | Check |
|---|---|---|---|
| J/MNRAS/519/5271 (Christy+ 2023, ASAS-SN g band) | `table` | 378,861 | the column description gives 116,027 discoveries and 262,834 known variables: 378,861 |
| J/ApJS/249/18 (Chen+ 2020, ZTF periodic variables) | `table2` | 781,602 | the paper's catalogue size |
| | `table3` (suspected variables) | 1,381,527 | |
| II/366 (Jayasinghe+, ASAS-SN V band, AVSD version of 2021-10-08) | `catv2021` | 687,695 | |
| J/AJ/156/241 (Heinze+ 2018, ATLAS) | `table4` | 4,817,370 | |
| J/AJ/170/15 (Hattori+ 2025, TESS and ZTF rotation) | `table1` | 272 | the paper's 272 sources |

## Terms

No licence is stated in the exports. Each table is cited by its paper (bibcodes in `store-status.json`) and VizieR is acknowledged (Ochsenbein et al. 2000). The files stay local and are not redistributed in Git. Positions differ in epoch between catalogues (Hattori+ 2025 gives Gaia DR3 positions at 2016.0; others J2000 coordinates of their own epoch); a cross-match must say how it treats proper motion.

## Use

`catalogue_store.read_table(catalogue, table)` returns the columns and every row in `recno` order. Adding a catalogue: a `CatalogueSpec` in `catalogue_store.CATALOGUES`, then `tools/catalogue_store.py fetch --catalogue <id>`.
