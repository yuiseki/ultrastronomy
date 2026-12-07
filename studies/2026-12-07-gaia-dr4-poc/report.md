# Gaia DR4 as an independent survey and a local data source: report

- Date: 2026-12-07. Plan: `plan.md`, committed in `9947987` before any Gaia DR4 row of these objects was read. The plan was not changed; deviations from it are listed below.
- Mode: exploratory feasibility study on six fixed objects and one comparison source.
- The specification notes the plan cites as `tmp/studies/gaia-dr4-spec/notes.md` moved to `tmp/notes/gaia-dr4-spec/notes.md` on 2026-12-07, unchanged, when `tmp/studies/` was retired; the plan keeps its text.
- Code: `retrieve.py` (subcommands `stage-a`, `stage-a-resume`, `stage-b1`, `stage-b2`, `feasibility`) and `analyze.py`. Evidence: `evidence/`. Raw responses and the retrieved epoch rows are under `tmp/data/gaia-dr4/` (not committed; CC BY-NC 3.0 IGO).
- The per-band periods were recomputed independently from the stored Parquet rows with `periods2.best_period` by a second script, outside this study: the point counts, best periods and FAP of all 15 evaluable band series agree with `evidence/analysis.json`.

## Results

| Gaia DR3 | Gaia DR4 (match) | DR4 `phot_variable_flag` / best class (score) | DR4 1/`phot_g_freq` (d) | P_ref (d) | DR4 G: n, best P (d), class | BP: n, best P, class | RP: n, best P, class |
|---|---|---|---|---|---|---|---|
| 4408556953212027520 (HQ-001) | same id, 0.014 mas | VARIABLE / SOLARLIKE (0.9996) | 0.634752 | 0.634616 | 93, 0.634744, match | 83, 0.307948, no match | 76, 0.258261, no match |
| 4408609661049194368 (HQ-002) | same id, 0.006 mas | VARIABLE / SOLARLIKE (0.9997) | 0.663754 | 0.663738 | 86, 0.663749, match | 83, 0.171436, no match | 80, 0.272937, no match |
| 4408522284236062592 (HQ-003) | same id, 0.049 mas | VARIABLE / SOLARLIKE (0.9996) | 6.17138 | 6.180168 | 84, 6.174041, match | 81, 2.20573, no match | 82, 6.375059, no match (ratio 1.0315) |
| 4409349323138564352 (HQ-004) | same id, 0.040 mas | VARIABLE / SOLARLIKE (0.9984) | 0.421187 | 0.421176 | 63, 0.421197, match | 62, 0.159331, no match | 58, 7.531412, no match |
| 2828937044813337216 (HQ-005) | 2828937044814121728, 0.119 mas (a second neighbour, ...121600, 615 mas and +4.64 mag, is not a probable match) | VARIABLE / SOLARLIKE (0.62) | 0.061257 | 1.623919 | 95, 16.421056, no match, on the precession comb | 91, 9.423202, no match, on the comb | 87, 0.283801, no match |
| 4281707018268524928 (p146 target) | same id | VARIABLE / S (0.99996) | 0.312288 | 0.312283 | not retrieved | not retrieved | not retrieved |
| 4281707018265731072 (p146 neighbour, comparison) | same id, 0.134 mas | NON_VARIABLE (0.0006) | 0.042459 | 0.312283 | not retrieved | not retrieved | not retrieved |

- Every DR3 id has exactly one `probable_match`. Six keep their DR3 id; HQ-005's DR4 id differs.
- `has_epoch_photometry` is true for all seven.
- All G series span about 1,950 d (BJD TCB 2456911.7 to 2458861.8 for HQ-001). No row was lost to the row filters in G.
- `periods2` log10 FAP in G, reported and not interpreted: -7.12 (HQ-001), -2.55 (HQ-002), -2.32 (HQ-003), -2.61 (HQ-004), -3.82 (HQ-005).
- Power at 1/P_ref: in HQ-002 G it is the top peak, in HQ-004 G the second. In HQ-001 G it ranks 510 of 13,092 peaks and in HQ-003 G 540 of 11,722, although both best periods match. The grid step is about 1.7e-4 d^-1 for a 1,950 d span, so a relative period difference of about 2e-4 between ZTF and Gaia moves the grid point nearest 1/P_ref off the peak. The rank is therefore not a useful number at this resolution.
- Scanning law: the best G and BP frequencies of HQ-005 (1/16.421 and 1/9.423 d^-1) lie within 0.002 d^-1 of a precession comb frequency. No other best frequency, and no `phot_g_freq`, is flagged.
- `spurious_signal`: `phot_g_scanangle_sig24` is 1.04 to 5.77 where given, below the threshold 7.206 that applies to every object (median G > 15). HQ-004's value is null and was not evaluated. `phot_g_corr_ipd` is -0.06 to 0.40, `phot_g_corr_exf` -0.09 to 0.19.

## What was computed, and what failed

Stage A (ESA Gaia Archive TAP, anonymous; every attempt is in `evidence/requests.json` with URL, ADQL, UTC time, status, bytes and SHA-256). The ESA service was overloaded: its 503 body read "synchronous job rejected due to maximum number of synchronous queued jobs (150) reached".

| Query | Attempts | Outcome |
|---|---|---|
| 1 `dr3_neighbourhood` | ESA 503, ESA retry 200 | retrieved |
| 2 `all_source_flags` | ESA 503, ESA retry 503, ARI 200 | retrieved |
| 3 `vari_classifier_result` (Ovr) | ESA 503, ESA retry 503, ARI timed out (120 s) | not retrieved |
| 4 `vari_summary` | ESA 503, ESA retry 408, ARI timed out (120 s) | not retrieved |
| 5 class-table periods | not sent: it depends on query 4 | not retrieved |
| 6 `spurious_signal` | ESA 200 | retrieved |

Stage B route 1 (DataLink, one GET for the seven ids, ECSV, `DATAMODEL_GAIA`): 503 at 00:46:32Z, and 503 again on the retry ten minutes later. Nothing retrieved.

Stage B route 2 (DuckDB `httpfs` on the official Parquet files) was then used for all seven sources, as the plan requires for every source route 1 did not deliver. Five were read. The two p146 sources were not: reading their row group would have passed the 500 MB cap, so the route stopped there.

## Feasibility of a local HEALPix Parquet store (question 4)

What was read:

- Files: `https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/data/region=<R>/sector_<NNN>/EpochPhotometry_<R>_<NNN>_<KKK>.parquet`. Regions are named by the HEALPix tile that holds them; a source's region is found from its level-12 index `source_id >> 35` and `_data_file_sizes.txt`.
- Schema: one row per field-of-view transit, the `DATAMODEL_GAIA` columns; `phot_ccd_proc_flags` and `xp_ccd_info_flags` are lists.
- Layout: two row groups of about 2,150,100 rows per file. Every row group carries `source_id` min/max statistics, and each target lay in a single row group, so 95.5 to 98 % of the row groups of its region were skipped.
- Cost per source: the footer of each file in the region (262,144 bytes each), then one whole row group, about 134 MB (133,589,667 bytes for HQ-001). HQ-002 and HQ-003 sit in the same row group as HQ-001 and cost nothing more.
- Transferred in total: 415,093,446 bytes (Content-Length; range reads have no SHA-256), including 262,144 bytes from a first run that stopped on a script error.
- Region sizes: `7221` (HQ-001 to HQ-004) 2.46 GB; `432` (HQ-005) 5.54 GB; `71231` (both p146 sources) 3.22 GB.
- The 694 patches explored so far lie in 15 HATS pixels, covered by 13 regions: 168 files, 36.6 GB. The whole product is 1,788 regions, 7.07 TB.

What follows from it:

- Reading a few sources by `source_id` without downloading a region works, but each new row group costs about 134 MB, so it suits a handful of objects, not a patch.
- A local copy of the 13 covering regions (36.6 GB) costs as much as about 270 single-source reads, and then any source in the explored sky can be read locally with DuckDB under the same `region=<R>` layout. Whether to keep that copy is a storage decision for the person; this study downloaded no region.
- The retrieved rows are kept in that layout already: `tmp/data/gaia-dr4/epoch_photometry/region=<R>/source_id=<id>_route2.parquet`.

## What was inferred

- HQ-001 to HQ-004: DR4 G epoch photometry gives the ZTF and ATLAS period within 2 %, and DR4's own `phot_g_freq` gives it too. This is consistency with the existing result, not new support: the FAP is not calibrated for Gaia sampling, and BP and RP show the period for no object.
- HQ-005: the best G and BP frequencies fall on the precession comb, and neither the search nor `phot_g_freq` gives 1.623919 d. This is not a rejection.
- p146: `phot_g_freq` of the target gives the reference period and the neighbour 4.70" away is classified NON_VARIABLE with an unrelated `phot_g_freq`. That points to the target but does not settle attribution, because the epoch rows of the two were not read and the two sources' transits were not compared.
- Every access failure above is a failure to retrieve, not a scientific null.

## The four states

- Scientific support: unchanged for every object. The plan does not let this study move any object.
- Novelty: Gaia DR4 publishes all six objects as VARIABLE with a best class (`all_source_flags`, an automated classification), and a dominant G frequency in `spurious_signal`. Under the plan, the novelty status in `HUMAN_QUEUE.md` is updated in a separate commit after this report, and the submitter of HQ-003 is told. Note on dates: DR4 went public on 2026-12-02, after the ZTF studies of 2026-12-01 and after the HQ-003 VSX submission (2026-12-01 23:08 UTC).
- External registration: unchanged. Nothing was submitted; no ATLAS request was made.
- Human queue: unchanged by this report.

## Deviations from the plan

1. Query 4: the ESA retry returned 408 "Job timeout/aborted". The script first treated it as a rejected query and skipped the ARI attempt; the bug was fixed and the one ARI attempt allowed by the plan was sent about 2 minutes later than intended. No query was sent more than three times.
2. The ARI client timeout of 120 s was chosen by the script; the plan does not set one.
3. One TAP `/tables` metadata request (no rows) was sent to read column names. It is not counted among the six queries.
4. The first route-2 run stopped after one footer read (262,144 bytes) on a script error (`length()` on a BLOB). Those bytes count toward the cap of the second run.
5. Route 2 stopped when the next row group would have crossed 500 MB, not on reaching it.
6. `analyze.py` adds two outputs the plan does not list: the `phot_g_freq` comparison with P_ref, and the store cost of the explored patches.
7. DuckDB loaded an `httpfs` extension already installed for the user; auto-install was off, so no extension was fetched.

## Not checked

- Queries 3 to 5: no Ovr class, no `vari_summary` values, no class-table periods. A later study can retry them when the archive is not overloaded.
- The p146 target and its neighbour have no epoch rows, so the plan's comparison on equal terms was not possible.
- Route 1 and route 2 rows were not compared, because route 1 delivered nothing.
- Per-epoch flags were not used. The comb test was applied to the best frequency only.
- What SOLARLIKE and S mean as DR4 classes was not read for this report.

Credit: ESA/Gaia/DPAC (Gaia Collaboration et al. 2016b; 2026b). Gaia data are under CC BY-NC 3.0 IGO.
