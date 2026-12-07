# periods2 on Gaia DR4 epoch photometry: pilot report

- Date: 2026-12-07. Plan: `plan-pilot.md` (committed in `cf3e324` before the store was read for this purpose). Script: `pilot.py` (stages `select`, `select_unflagged`, `run`, `summary`). `periods2` unchanged.
- Evidence: `evidence/pilot-samples.json` (hash check, flag values, exclusion list, sample ids), `evidence/pilot-exp{1,2,3,4,7}-*.jsonl` (a header line, then one source per line, with seeds), `evidence/pilot-summary.json` (every table, and experiments 5 and 6).
- Run: local store only, no network request, under the memory and CPU limits. 1,802 `periods2` calls took 154 s (about 0.07 s each); the one batched epoch read of 1,861 sources took 62 s. The whole pilot took about 10 minutes.
- The experiments were run by a subagent. Numbers checked here by recounting from the evidence files: experiment 1 (1 of 1,500 draws at log10 FAP <= -2), experiment 2 (0 of 300 constant; 10 and 4 of 300 unflagged at -2 and -3), experiment 4 (the G outcome table), and experiment 6 (the no-cut chance rate, recomputed independently: 2.13 % constant, 1.93 % unflagged).

## Samples

- Hash selection: DuckDB `sha256('pilot:' || source_id)` equals Python `hashlib` on 20 ids. "First N that qualify" was read as: in the sample's definition, not excluded, and at least 50 G rows after the row filters; skipped ids are recorded.
- Exclusion: the 143 DR4 sources within 5" of the 110 candidate positions (`ZTFDR-415210200007574` has no committed position; its period is in the P_ref list).
- `phot_variable_flag` in the 13 regions: `NON_VARIABLE` 8,275,005; `NOT_AVAILABLE` 14,860,388 (14,176,310 with epoch photometry); `POSSIBLE` 462,790; `VARIABLE` 1,451,658; no null. The plan expected empty values; the column holds `NOT_AVAILABLE` (`docs/gaia-dr4.md` corrected).
- `constant` (`NON_VARIABLE`): 300 (132 skipped with fewer than 50 G rows). Median 65 to 82 G rows per source across samples.
- `unflagged`: 300, all `POSSIBLE`. Deviation: the first pass found 2 qualifying ids in 600; a second pass in the same hash order went to rank 23,733. Of the 23,018 `NOT_AVAILABLE` ids in those ranks none has 50 G rows (19,858 have exactly one). In practice the "Gaia unclassified" pool of stage 4 is the `POSSIBLE` sources.
- `benchmark`: 60 per class table. Published periods: `pf`, or `p1_o` where `pf` is null (RR Lyrae, Cepheids); first `model_phot_frequency` (long-period variables).

## Results

1. Gaussian null on real times (300 constant sources x 5 draws). log10 FAP <= -2 in 1 of 1,500 draws (0.07 %), none at -3. Quantiles: 1 % at -1.30, median -0.13. On Gaia sampling the nominal `periods2` FAP is conservative for white noise.
2. Real-data null. Constant: 0 of 300 at <= -2 (1 % quantile -1.26). `POSSIBLE`: 10 of 300 at <= -2 (3.3 %), 4 at <= -3 (1.3 %), none at <= -5 (1 % quantile -3.14). `POSSIBLE` sources may hold real variables, so this is an upper bound on the false-alarm rate of that pool.
3. Injection and recovery (3,000 sinusoids in the constant light curves). Best period within 2 %: 64.3 % (6 at 1/2 or 2); 165 injected frequencies (5.5 %) fall in the `periods2` mask. Recovered with log10 FAP <= -2: 54.6 %; -3: 51.3 %; -5: 44.2 %; -10: 18.5 %.

   | Amplitude / robust scatter | < 0.5 | 0.5-1 | 1-2 | 2-4 | 4-8 | >= 8 |
   |---|---|---|---|---|---|---|
   | recovered | about 1 % | 15.5 % | 64.7 % | 89.3 % | 94.0 % | 93.4 % |

   | Median G | < 17 | 17-18 | 18-19 | 19-20 | >= 20 |
   |---|---|---|---|---|---|
   | recovered | about 90 % | 83.1 % | 71.0 % | 54.5 % | 42.2 % |

   By period, 59 to 70 % in every bin from 0.1 to 100 d; with amplitude over scatter >= 2, 93 to 98 % below 10 d and 86 to 87 % at 10 to 100 d. By number of points, 51.8 % at 50 to 60 rising to 77.4 % at 100 to 150. Half of the constant sources have median G >= 19; the G dependence is mostly the amplitude over scatter.
4. Benchmark against Gaia's published periods (G match / evaluable; BP; RP). Agreement with Gaia's own pipelines, not truth.

   | Table | G | BP | RP | Note |
   |---|---|---|---|---|
   | `VariEclipsingBinary` | 0/60 | 1/47 | 1/45 | G harmonic 45/60: `periods2` finds half the orbital period |
   | `VariRrlyrae` | 53/60 | 26/43 | 18/38 | |
   | `VariCepheid` | 57/60 | 35/47 | 31/48 | |
   | `VariLongPeriodVariable` | 7/60 | 2/38 | 2/48 | 38 published frequencies below 0.01 d^-1, outside the grid |
   | `VariRotationModulation` | 11/60 | 1/52 | 1/52 | |
   | `VariShortTimescale` | 10/60 | 4/44 | 1/40 | only 12 published periods inside 0.1-100 d |

   Pulsators with large amplitudes are found in G; rotation and short-timescale periods mostly are not. BP and RP are much weaker than G.
5. Scanning-law aliases: best frequencies within 0.002 d^-1 of the precession comb, against 1.09 % for uniform frequencies: Gaussian 1.27 %, constant 2.33 %, `POSSIBLE` 10.3 % (and 16.3 % below 0.2 d^-1 against 1.9 %). The 4 and 8 d^-1 test is empty by construction: `periods2` masks every frequency within 0.01 d^-1 of an integer.
6. Chance coincidence with the candidates' ZTF periods (111 P_ref; probability per light curve and P_ref of a best period within 2 % of P_ref, P_ref/2 or 2 P_ref):

   | Null set | no cut | log10 FAP <= -2 | <= -3 | <= -5 |
   |---|---|---|---|---|
   | Gaussian (1,500) | 2.07 % (match alone 0.84 %) | 0.003 % | 0 | 0 |
   | constant (300) | 2.11 % | 0 | 0 | 0 |
   | `POSSIBLE` (300) | 1.93 % | 0.036 % | 0.009 % | 0 |

   Uniform frequencies on the grid give 2.02 %. For the shortest P_ref a single reference reaches 6.9 to 7.7 %.

   Joint events counted directly (`pilot_joint.py`, `evidence/pilot-joint-events.json`): for each P_ref, the number k of null light curves whose best period is a match or harmonic of P_ref and whose log10 FAP is at or below T, both on the same light curve; the largest k over the 111 P_ref, and its one-sided 95 % Clopper-Pearson upper bound (`intervals.clopper_pearson_upper`).

   | Null set (N curves) | T = -2: max k, upper bound | T = -2 off comb | T = -3 | T = -3 off comb |
   |---|---|---|---|---|
   | Gaussian draws (1,500) | 1, 0.0032 | 1, 0.0032 | 0, 0.0020 | 0, 0.0020 |
   | constant (300) | 0, 0.0099 | 0, 0.0099 | 0, 0.0099 | 0, 0.0099 |
   | `POSSIBLE` (300) | 3, 0.026 | 1, 0.016 | 2, 0.021 | 1, 0.016 |

   The pilot bounds the joint rate only to the order of 1e-2 per P_ref, and in `POSSIBLE` it observes joint events at -2 and -3 (up to 3 of 300 for one P_ref, about 1 %). The Gaussian draws are 5 per source on the same times and are counted as separate trials, which may be optimistic.

   Correction (2026-12-07, before the main experiment's results were read): an earlier version of this report said "from 0 of 300 constant light curves passing -2, the joint rate is below about 1 % x 2 % = 2e-4 at 95 % (rule of three)". That multiplied a bound on the FAP pass rate by the no-cut match rate, assuming the two independent, which nothing guarantees; and the `POSSIBLE` counts above contradict it. It is replaced by the direct counts.
7. Flags and errors (300 constant sources, 22,374 rows). Rows removed by the filters: median 0, at most 5 % of a source. Robust scatter over the epoch error: median 1.13 (quartiles 1.02 to 1.27); 1.69 below G 15, 1.22 at 15 to 17, 1.16 at 17 to 19, 1.07 fainter: the documented underestimate, largest for bright stars. `transit_acq_flags` and `transit_proc_flags` are non-zero in every row (needs the bit definitions); `phot_ccd_proc_flags` non-zero in 20.7 % of elements; `xp_ccd_info_flags` 1 non-zero of 44,748.

## What it means

- Without a FAP cut, a Gaia best period lands on a given ZTF period (or its half or double) by chance about 2 % of the time; within 2 % alone, about 0.8 %. In the re-evaluation study 44 of 107 evaluable primaries matched or were harmonic; about 2 would by chance. As a population the agreement is real; for one object, a match without a cut carries a false-match probability of about 2 %, higher for short periods.
- With log10 FAP <= -2, the pilot shows no joint event in 300 constant light curves (one-sided 95 % upper bound 0.0099 per P_ref) and up to 3 of 300 for one P_ref in `POSSIBLE` (upper bound 0.026). The pilot cannot show a false-match probability near 1e-3; that needs several thousand null light curves per set (zero events in N give an upper bound of 1 - 0.05^(1/N), at most 1e-3 only for N >= 2,995). (Corrected: this line said 2e-4 and 3.6e-4, from products that assumed independence; see experiment 6.)
- A non-match is weak evidence against a period: about a third of injected sinusoids are missed, most below amplitude twice the scatter or fainter than G 19, and Gaia's rotation and eclipsing-binary periods are mostly not recovered as such (eclipsing binaries come out at half the orbital period, which the harmonic class already counts).
- The scanning-law comb attracts real-data best frequencies, strongly in `POSSIBLE`. The comb flag is needed in any rule; the nominal FAP does not protect against it (as Gaia's own documentation says).
- A search for "unclassified" Gaia sources means the `POSSIBLE` pool (462,790 sources in the 13 regions), not `NOT_AVAILABLE`, which has almost no epoch data.

## Decisions for `plan-main.md`

- Null sets large enough to measure the joint false-match rate at log10 FAP -2 and -3 (thousands of constant light curves and Gaussian draws), drawn with a new hash prefix.
- The support rule: a Gaia G match or harmonic, log10 FAP at or below a threshold, not on the comb, with its false-match probability per object stated from the main nulls, including the dependence on P_ref.
- Whether to test a second version: the pilot does not show a defect in `periods2` that a new version would fix (its FAP is conservative; misses are from low amplitude). No new version is planned now.

Credit: this work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC). Gaia Collaboration et al. (2016b, 2026b).
