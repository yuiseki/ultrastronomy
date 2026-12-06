# Gaia DR4 as an independent survey and a local data source: proof of concept

- Date: 2026-12-07. Gaia DR4 was released on 2026-12-02 (66 months, 2014-07-25 to 2020-01-20).
- Mode: exploratory feasibility study on six fixed objects. It reads no Gaia DR4 row of any object before this plan is committed.
- Specification read beforehand, from primary pages only: `tmp/studies/gaia-dr4-spec/notes.md` (not committed; the URLs it cites are repeated below where a rule depends on them), and `studies/2026-12-06-p502-gaia-dr4-epoch-followup/` (one TAP query succeeded; one DataLink request was disconnected).

## Questions

1. Does each object's Gaia DR3 source id map to a DR4 source (`gaiadr4.dr3_neighbourhood`, `probable_match`), and does DR4 publish epoch photometry for it (`all_source_flags.has_epoch_photometry`)?
2. Does DR4 classify the object as variable, with which class and which published period (`all_source_flags.phot_variable_*`, `vari_classifier_result` with `classifier_name = 'Ovr'`, `vari_summary.in_vari_*`, the period column of each class table it is in, `spurious_signal.phot_g_freq` and its FAP)?
3. In DR4 G, BP and RP epoch photometry, does the frozen `periods2` search find the period that ZTF found, and is the result exposed to Gaia's scanning-law artefacts?
4. Can DR4 epoch photometry be read for a few sources by `source_id` straight from the official HEALPix-partitioned Parquet files with DuckDB, without downloading whole regions, and what would a local HEALPix Parquet store cost?

## Objects (fixed)

The six objects whose scientific state is `independently_supported` (ATLAS), and one comparison source.

| Gaia DR3 | ZTF r light curve | Queue | Reference period (ZTF r, `periods2`) | Source of the reference |
|---|---|---|---|---|
| 4408556953212027520 | ZTFDR-430213200005392 | HQ-001 | 0.634616 d | `studies/2026-12-01-ztfdr-430213200005392-catflags0/report.md` |
| 4408609661049194368 | ZTFDR-430213100003325 | HQ-002 | 0.663738 d | `studies/2026-12-01-hats-n5-7831-p006/evidence/discovery-summary.json` |
| 4408522284236062592 | ZTFDR-430213100004619 | HQ-003 | 6.180168 d | `studies/2026-12-01-hats-n5-7831-p007/evidence/discovery-summary.json` |
| 4409349323138564352 | ZTFDR-430212200004362 | HQ-004 | 0.421176 d | `studies/2026-12-01-hats-n5-7832-p010/evidence/discovery-summary.json` |
| 2828937044813337216 | ZTFDR-598204100004979 | HQ-005 | 1.623919 d | `studies/2026-12-05-hats-n5-5025-p251/evidence/discovery-summary.json` |
| 4281707018268524928 | ZTFDR-488212400034592 | none | 0.312283 d | `studies/2026-12-04-hats-n5-7605-p146/evidence/discovery-summary.json` |
| 4281707018265731072 | (comparison) | none | 0.312283 d | the Gaia DR3 neighbour 4.70" from the p146 target, whose attribution is open (`studies/2026-12-06-gaia-4281707018268524928-neighbour-position-esa/`) |

No other source is queried.

## Stage A: catalogue rows (ESA Gaia Archive TAP)

Synchronous ADQL queries to `https://gea.esac.esa.int/tap-server/tap/sync`, anonymous, each restricted to the seven DR3 ids above or to the DR4 ids they map to. At most six queries:

1. `gaiadr4.dr3_neighbourhood` where `dr3_source_id` is one of the seven: `source_id`, `dr3_source_id`, `angular_distance` (mas), `magnitude_difference`, `probable_match`.
2. `gaiadr4.all_source_flags` for the returned DR4 ids: `has_epoch_photometry`, `phot_variable_flag`, `phot_variable_score`, `phot_variable_best_class`.
3. `gaiadr4.vari_classifier_result`, `classifier_name = 'Ovr'`: `classifier_best_class_name`, `classifier_best_class_prob`.
4. `gaiadr4.vari_summary`: the `num_selected_*` and `time_duration_*` columns for G (FoV), BP and RP, under the names the table's TAP metadata gives, and every `in_vari_*` flag.
5. For each class table a source is flagged in by query 4, its period column (`vari_eclipsing_binary.frequency`, `vari_rotation_modulation.best_rotation_period`, `vari_rrlyrae.pf`, `vari_cepheid.pf`, `vari_long_period_variable.model_phot_frequency`, `vari_short_timescale.frequency`).
6. `gaiadr4.spurious_signal`: `phot_g_freq`, `phot_g_freq_fap`, `phot_g_scanangle_sig24`, `astro_scanangle_sig35`, `phot_g_corr_ipd`, `phot_g_corr_exf`, `phot_g_n_obs`.

A DR3 id with no `probable_match` row is reported as unmapped and gets no epoch request; a DR3 id with several probable matches gets all of them, reported separately. If the ESA TAP service fails, each query is retried once after 10 minutes; then the same query once at the ARI TAP service (`https://gaia.ari.uni-heidelberg.de/tap`), which lists these tables. Request, time, status, bytes and SHA-256 of every response are recorded.

## Stage B: epoch photometry

Route 1, ESA DataLink: one anonymous GET to `https://gea.esac.esa.int/data-server/data` with `RETRIEVAL_TYPE=EPOCH_PHOTOMETRY`, `ID=<the mapped DR4 ids with has_epoch_photometry, comma separated>` (at most 50 per call, documented), `FORMAT=ECSV`, `DATA_STRUCTURE=DATAMODEL_GAIA`. On failure, one retry after 10 minutes. Response cap 50 MB.

Route 2, official Parquet over HTTP (also question 4): for the HQ-003 source, and for every source route 1 did not deliver, DuckDB (`httpfs`) reads `https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/data/region=<R>/sector_*/EpochPhotometry_<R>_*.parquet` with a `source_id` filter, where `<R>` is the region that contains the source's level-12 HEALPix index (`source_id >> 35`), derived from `_data_file_sizes.txt`. First only the Parquet footers are read to learn the schema and the row-group statistics of `source_id`; rows are read only if the statistics allow skipping most of the file. Hard cap: 500 MB transferred over the whole route, measured; at the cap, stop and record. No whole region is downloaded.

Where things go: raw responses under `tmp/data/gaia-dr4/2026-12-07-gaia-dr4-poc/`, and the retrieved rows as Parquet under `tmp/data/gaia-dr4/epoch_photometry/region=<R>/` (the layout a local store would use). Not committed: Gaia rows are licensed CC BY-NC 3.0 IGO, and the repository keeps raw survey data out. Committed: request parameters, hashes, counts, and the derived numbers below.

## Analysis (fixed)

For each mapped DR4 source and each band (G, BP, RP), separately:

- Rows: finite time and finite positive flux; for G also `g_n_obs > 0`. Time is `<band>_obs_time + 2455197.5` (BJD, TCB), each band with its own time column. Magnitude `-2.5 log10(flux)`, median subtracted. Counts in and out are reported.
- Flux errors are not used (known DR4 issue: epoch errors need renormalisation, `https://www.cosmos.esa.int/web/gaia/dr4-known-issues`).
- Search: `ultrastronomy.periods2.best_period`, unchanged (its grid 0.01-10 d^-1, its masks, at least 50 points). Fewer than 50 rows: band not evaluable.
- Match: the band's best period P_G is compared with the reference P_ref of the table above. `match` if |P_G/P_ref - 1| <= 0.02; `harmonic` if the same holds for P_ref/2 or 2 P_ref; otherwise `no match`. For each band the `periods2` power at the frequency closest to 1/P_ref is also reported, with its rank among the grid's peaks.
- Scanning law: the band's best frequency is flagged when within 0.002 d^-1 of a precession comb frequency (m x 5.8 + n)/365.25 d^-1 for integers |m| <= 6, |n| <= 10 with f > 0, or within 0.01 d^-1 of k x 4 d^-1 (6 h spin) for k = 1, 2. The DR4 `spurious_signal` values are reported against the documented thresholds (`phot_g_scanangle_sig24 > 7.206` for median G > 15). A flag is a reason for inspection, not a classification.
- The `periods2` false-alarm probability is reported and not interpreted: it is not calibrated for Gaia sampling, and the documentation says a low FAP gives no protection against scanning-law signals.
- The p146 target and its neighbour are compared on equal terms: which of the two shows the reference period, if either.

## What the results can and cannot change

- Scientific support: not changed by this study. A `match` in sparse DR4 data with an uncalibrated false-alarm rate is described as consistent with the ZTF and ATLAS period, nothing more; `no match` is not a rejection.
- Novelty: if DR4 publishes a variability class or a period for an object, the report says so, with the table and value. The novelty status recorded in `HUMAN_QUEUE.md` is then updated in a separate commit after the report, and for HQ-003 the submitter is told (the VSX submission is theirs). An absent DR4 entry does not support novelty.
- External registration: not changed. Nothing is submitted anywhere. No ATLAS request.

## Feasibility (question 4) is answered by

The Parquet schema and row-group layout as read; bytes transferred per source with route 2; whether `source_id` statistics allow row-group skipping; and from `_data_file_sizes.txt`, the size of the regions that contain the six objects. The report then states what a local store of whole regions would cost for the patches explored so far.

All computation over the data runs under `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`.

Credit: ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b).
