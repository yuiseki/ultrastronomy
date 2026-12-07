# Local Gaia DR4 store: report

- Date: 2026-12-07. Plan: `plan.md` (infrastructure; no row of a candidate was read for a scientific purpose here).
- Result: the store is complete. 324 of 324 files are present, each checked against the official size and MD5 before it was put in place. No file failed (`tmp/gaia-dr4-store/last-failures.json` is empty; the fetch log has no retry).

## What is there

`evidence/store-status.json` (per product: files and bytes expected from the official index, files present and verified):

| Product | Files | Bytes |
|---|---|---|
| `Photometry/EpochPhotometry` | 168 | 36,568,714,006 |
| `GaiaSource` | 14 | 3,128,190,056 |
| `SpuriousSignal` | 13 | 915,995,544 |
| `Variability/VariSummary` | 13 | 685,140,964 |
| `All-source/AllSourceFlags` | 13 | 426,185,813 |
| `Variability/VariRotationModulation` | 13 | 210,158,990 |
| `Variability/VariClassifierResult` | 13 | 158,806,048 |
| `Cross_match/Dr3Neighbourhood` | 13 | 147,340,749 |
| `Variability/VariLongPeriodVariable` | 13 | 1,842,958 |
| `Variability/VariShortTimescale` | 13 | 1,679,546 |
| `Variability/VariRrlyrae` | 13 | 1,659,076 |
| `Variability/VariEclipsingBinary` | 13 | 1,535,231 |
| `Variability/VariCepheid` | 12 | 869,281 |
| Total | 324 | 42,248,118,262 |

The plan's table gives 337 files; that total was added wrongly. Its rows add to 324, which is what the official index lists for these regions and what was fetched.

`evidence/manifest.jsonl`: one line per file with product, path, region, size, official MD5, SHA-256, source URL and UTC retrieval time (sorted copy of `tmp/data/gaia-dr4/manifest.jsonl`). `evidence/schemas.json`: the Parquet schema, row count and row-group count of one file per product.

## Timing

First file 2026-12-07T03:41:33Z, last 04:47:27Z (66 minutes for 42.2 GB). The first part ran with one connection at about 3 MB/s; it was stopped and restarted with four parallel connections (about 11 MB/s). The restart reused every finished file without a request and resumed nothing partial: the idempotence and resume paths worked on the real server.

## What was found about the data

- The bulk epoch-photometry files hold one row per transit (3,750,035 rows in the first file of region 01122), not one row per source with list columns as the archive's data model shows. `docs/gaia-dr4.md` had said list columns; it was corrected, and `gaia_dr4.epoch_photometry` now gathers the transit rows of each source into lists ordered by `transit_id` (test `test_epoch_photometry_gathers_transit_rows_into_lists_ordered_by_transit`, on a fixture laid out as the real files).
- Smoke test on the real store, under the memory limit: `epoch_photometry` of HQ-001's DR4 source `4408556953212027520` returns 93 transits in 0.2 s; `cone` at its position with 5" returns that source at 0.18" in 0.1 s; `AllSourceFlags.phot_variable_flag` is `VARIABLE` in 0.1 s. These repeat what the PoC read over HTTP.

## Storage

42.25 GB added, of the 300 GB the mission allows. Nothing from the store is committed (CC BY-NC 3.0 IGO); the evidence files hold sizes, hashes, URLs and schemas only. Credit: ESA/Gaia/DPAC.
