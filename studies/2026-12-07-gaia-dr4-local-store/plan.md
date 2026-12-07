# Local Gaia DR4 store for the explored ZTF sky

- Date: 2026-12-07. Infrastructure, not a scientific test: nothing here reads a row of a candidate. The studies that do are planned separately, each committed before it reads the store.
- Follows `studies/2026-12-07-gaia-dr4-poc/` (question 4): reading single sources over HTTP costs one row group (about 134 MB) each, while the 13 regions covering the explored patches cost 36.6 GB of epoch photometry.

## What is fetched

The 13 regions in `regions.json` (they cover the 15 HATS pixels of the 694 patches explored up to the registry update of 2026-12-06T12:54:24Z), for these products of the official bulk-download repository `https://cdn.gea.esac.esa.int/Gaia/gdr4/`:

| Product | Files | GB |
|---|---|---|
| `Photometry/EpochPhotometry` | 168 | 36.57 |
| `GaiaSource` | 14 | 3.13 |
| `SpuriousSignal` | 13 | 0.92 |
| `All-source/AllSourceFlags` | 13 | 0.43 |
| `Cross_match/Dr3Neighbourhood` | 13 | 0.15 |
| `Variability/VariClassifierResult` | 13 | 0.16 |
| `Variability/VariSummary` | 13 | 0.69 |
| `Variability/VariRotationModulation` | 13 | 0.21 |
| `Variability/VariEclipsingBinary`, `VariRrlyrae`, `VariShortTimescale`, `VariCepheid`, `VariLongPeriodVariable` | 64 | < 0.01 |
| Total | 337 | 42.25 |

A product partitioned into other regions than the epoch photometry (`VariCepheid`) is fetched for every region that overlaps one of the 13 (`gaia_dr4.files_for_regions`). The catalogue tables are fetched so that mapping (DR3 to DR4), flags, classes and periods are read locally: the ESA TAP service was overloaded throughout the PoC.

## How

- `tools/gaia_dr4_store.py` with `src/ultrastronomy/gaia_dr4.py`. Files go to `tmp/data/gaia-dr4/<product>/data/region=<R>/sector_<NNN>/`, the official layout, used as downloaded: no copy, no conversion.
- Each file is written to `.part`, resumed with an HTTP Range request after an interruption, checked against the official `_data_file_sizes.txt` and `_MD5SUM.txt`, and only then renamed into place. A mismatch is deleted and reported. A file already recorded is not fetched again.
- `tmp/data/gaia-dr4/manifest.jsonl` records for each file: product, path, region, size, official MD5, SHA-256, source URL, UTC time.
- Budget: 60 GB for this fetch, refused before any request if exceeded. The mission allows 300 GB of additional storage in total.
- A failed file is retried three times with backoff, then listed in `tmp/gaia-dr4-store/last-failures.json`; the others continue. Failures are reported in `report.md`, not filled in.

## Queries

`gaia_dr4.epoch_photometry(source_ids)` and `gaia_dr4.query_by_source_ids(product, ids)` read only the regions holding the ids; an id outside every local region raises `NotInStore` (outside the store is not absent from DR4). `gaia_dr4.cone(ra, dec, radius)` reads `GaiaSource` in the regions touched by the cone and returns exact distances.

## Recorded when done

`evidence/store-status.json` (files expected and verified per product), `evidence/schemas.json` (the Parquet schema and row-group count of one file per product), a summary of the manifest, and timing. No Gaia row is committed (CC BY-NC 3.0 IGO; credit ESA/Gaia/DPAC).
