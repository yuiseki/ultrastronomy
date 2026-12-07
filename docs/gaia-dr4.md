# Gaia DR4 in ultrastronomy

Gaia DR4 (released 2026-12-02; 66 months of data, 2014-07-25 to 2020-01-20) gives G, BP and RP time series for most sources. It is used here as an independent survey for validating ZTF periods, as a novelty source (published classes and periods), and as a survey to search in. Facts below are from the primary pages, cited; the reading notes they come from are not committed.

## The local store

- Files: the official bulk-download repository `https://cdn.gea.esac.esa.int/Gaia/gdr4/<product>/data/region=<R>/sector_<NNN>/<Name>_<R>_<NNN>_<KKK>.parquet`, kept as downloaded under `tmp/data/gaia-dr4/<product>/` (`data_dir()/gaia-dr4`). `_data_file_sizes.txt` and `_MD5SUM.txt` of each product are in `tmp/data/gaia-dr4/_meta/<product>/`.
- Regions are HEALPix NESTED pixels: first character the level-0 tile (`0`-`9`, `A`, `B`), then one base-4 digit per level. A source's level-12 pixel is `source_id >> 35`; it lies in the region whose name prefixes that pixel (`gaia_dr4.pixel_string`, `region_of`). Products differ in partition (`VariCepheid` uses other regions); `files_for_regions` takes every region that overlaps.
- What is local: `studies/2026-12-07-gaia-dr4-local-store/` (13 regions covering the explored ZTF patches; epoch photometry, `GaiaSource`, flags, DR3 cross-match, variability tables, `SpuriousSignal`). `tools/gaia_dr4_store.py status --regions <file>` says what is present and verified.
- Adding regions: list them in a regions file, `tools/gaia_dr4_store.py plan` to see the size, then `fetch --budget-gb N`. Fetching is resumable and idempotent; every file is checked against the official size and MD5 before it is put in place, and `tmp/data/gaia-dr4/manifest.jsonl` records size, MD5, SHA-256, URL and time. Logs: `tmp/gaia-dr4-store/`.
- Queries (`ultrastronomy.gaia_dr4`, DuckDB, needs `uv sync --extra studies`): `epoch_photometry(ids)`, `query_by_source_ids(product, ids)` read only the regions that hold the ids; `cone(ra, dec, radius_deg)` reads `GaiaSource` in the regions a cone touches and returns `dist_arcsec`. An id or cone outside the local regions raises `NotInStore`: outside the store is not absent from DR4.
- Nothing from the store is committed (CC BY-NC 3.0 IGO). Commit derived numbers, ids and hashes.

## Identifiers

- DR3 to DR4: `Dr3Neighbourhood` (`source_id` DR4, `dr3_source_id`, `angular_distance` in mas, `magnitude_difference` DR4 minus DR3, `probable_match`: separation below 60 mas and -0.25 <= dG <= 0.35). 95.75 % of DR3 sources keep their id; 3.02 % have a probable match with another id. Always go through the table. The photometric criterion can reject a genuine variable. ([cross-match](https://gea.esac.esa.int/archive/documentation/GDR4/Catalogue_consolidation/chap_cu9dr3xm/sec_cu9dr3xm_quick_inspection/))

## Epoch photometry

- The bulk files hold one row per transit (about 3.75 million rows per file): `source_id`, `transit_id`, `g_obs_time`, `g_flux`, `g_flux_error`, `g_n_obs`, `g_mag`, the same for `bp_` and `rp_`, and per-transit flag columns (the full schema is in `studies/2026-12-07-gaia-dr4-local-store/evidence/schemas.json`). `gaia_dr4.epoch_photometry(ids)` gathers them into one dict of lists per source, ordered by `transit_id`; `query_by_source_ids(EPOCH, ids)` returns the rows as stored. (The archive's data model shows the same data as list columns, one row per source.) Times are BJD(TCB) - 2455197.5, separate per band. `g_n_obs = 0` means every AF flux was discarded. Missing BP/RP flux is NaN. ([data model](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry.html))
- There are no `rejected_by_*` columns. The variability pipeline's own choice of transits is the separate product `VariEpochFlags` (158 GB in full; not in the local store).
- Known issue: epoch flux errors must be renormalised with published coefficients, added in quadrature per magnitude bin and band. Studies here do not use the errors unless they apply that correction. ([known issues](https://www.cosmos.esa.int/web/gaia/dr4-known-issues))

## Periods and the scanning law

- Scanning law: 6 h spin, 63 d precession, transits of the two fields of view 106.5 min apart. ([scanning law](https://gea.esac.esa.int/archive/documentation/GDR4/Introduction/chap_cu0int/cu0int_sec_mission/cu0int_ssec_scanning_law_concepts.html))
- Spurious periods: between 0.005 and 0.2 d^-1 a comb at f = (m 5.8 + n)/365.25 d^-1, strongest at 31.5, 46.8 and 96.1 d; 30 % of sources with `phot_g_freq_fap < -2` sit on it. "A low false alarm probability therefore offers no protection against scanning-law related and scan-angle-dependent signals." Treat a coincidence as a flag for inspection. ([spurious signals](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_spursig/ssec_cu7var_spursig_qa.html))
- `SpuriousSignal.phot_g_freq` is the dominant G frequency of nearly every source, searched from 4.1e-4 to 25 d^-1; with `phot_g_scanangle_sig24` (spurious above 7.206 for median G > 15), `phot_g_corr_ipd`, `phot_g_corr_exf`. It is a diagnostic, not a variability classification.
- Classes: `AllSourceFlags.phot_variable_flag` (`VARIABLE`, `POSSIBLE`, `NON_VARIABLE`, `NOT_AVAILABLE`; never null in the 13 local regions, where `NOT_AVAILABLE` sources with epoch photometry almost never have 50 G transits), `phot_variable_score`, `phot_variable_best_class`; `VariClassifierResult` with `classifier_name = 'Ovr'` gives one row per source. Periods: `VariEclipsingBinary.frequency`, `VariRotationModulation.best_rotation_period`, `VariRrlyrae.pf`, `VariCepheid.pf`, `VariLongPeriodVariable.model_phot_frequency`, `VariShortTimescale.frequency`.
- `periods2` was calibrated for ZTF. Its behaviour on Gaia sampling is measured in `studies/2026-12-07-gaia-dr4-periods2-evaluation/`; until a rule is fixed there, its false-alarm probability on Gaia data is reported and not interpreted.

## The four states

A DR4 class or period of an object is novelty evidence (`prior_automated_classification`, or `prior_period_or_paper` for a published period that agrees). A Gaia period that agrees with ZTF is independent-survey evidence only under the rule fixed by the evaluation study. Neither changes external registration. A novelty status found after a patch was explored is recorded in the registry's `novelty_reassessments` (`ExplorationRegistry.reassess_novelty`), not by editing the patch record; the ledger shows how many patch-time novelty candidates are still without a prior report. On 2026-12-07 every one of the 11 had a DR4 entry (`studies/2026-12-07-gaia-dr4-candidate-reevaluation/`).

## Credit

"This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement." Cite Gaia Collaboration et al. (2016b) and (2026b). Licence CC BY-NC 3.0 IGO. ([credit](https://gea.esac.esa.int/archive/documentation/GDR4/Miscellaneous/sec_credit_and_citation_instructions/))
