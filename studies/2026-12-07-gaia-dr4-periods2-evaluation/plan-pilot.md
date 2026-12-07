# periods2 on Gaia DR4 epoch photometry: pilot

- Date: 2026-12-07. Committed before any row of the local store is read for this purpose.
- Why: `periods2` was built and calibrated for ZTF. Gaia samples a star 60 to 100 times in 5.5 years, in groups set by the scanning law (6 h spin, 63 d precession), so its false-alarm probability and its aliases are not known for Gaia. The re-evaluation of the candidates (`studies/2026-12-07-gaia-dr4-candidate-reevaluation/`) needs a false-match rate before a Gaia period can count as independent support.
- Pilot first: small samples, to size the main experiment and to see whether a new version is needed. The main plan (`plan-main.md`) is written and committed after this report and before its own samples are read. Pilot samples are not reused as the main experiment's evaluation data.
- Data: the local store of `studies/2026-12-07-gaia-dr4-local-store/` only. `periods2` is used unchanged.

## Samples (fixed, reproducible)

Selection is by a hash, never by looking at a light curve: rank sources by `sha256("pilot:" + str(source_id))` and take the first N that qualify, over all 13 regions.

- `constant`: `AllSourceFlags.has_epoch_photometry` true and `phot_variable_flag = 'NON_VARIABLE'`; N = 300.
- `unflagged`: `has_epoch_photometry` true and `phot_variable_flag` neither `VARIABLE` nor `NON_VARIABLE` (as the column's values are, recorded); N = 300. The pool of the "Gaia unclassified" search of stage 4.
- `benchmark`: sources in each class table with a published period, N = 60 per table (or all if fewer): `VariEclipsingBinary`, `VariRrlyrae`, `VariCepheid`, `VariLongPeriodVariable`, `VariRotationModulation`, `VariShortTimescale`.
- The candidates of the re-evaluation study and their 5" neighbours are excluded from every sample.

G band for every experiment; BP and RP only in experiment 4. Rows and magnitudes as in the PoC: finite time and positive flux, `g_n_obs > 0`, `-2.5 log10(flux)`, median subtracted, at least 50 points.

## Experiments

1. Gaussian null on real times (`constant`). Each light curve's magnitudes are replaced by Gaussian noise of its own robust scatter (1.4826 MAD), 5 draws per source with a fixed seed. Recorded: the `periods2` log10 FAP and best frequency of every draw. Gives the false-alarm rate of `periods2` at its thresholds when the only structure is the sampling.
2. Real-data null (`constant`, `unflagged`). `periods2` on the real G magnitudes. Recorded: log10 FAP, best frequency. Adds systematics and scanning-law signals to experiment 1.
3. Injection and recovery, into the real `constant` light curves. Sinusoids with period log-uniform in 0.1 to 100 d (the `periods2` grid), semi-amplitude log-uniform in 0.005 to 0.3 mag, random phase; 10 injections per source, fixed seed. Recovered: best period within 2% (and, counted apart, at 1/2 or 2 times). Reported against period, amplitude over robust scatter, median G and number of points.
4. Benchmark of published periods (`benchmark`). `periods2` on G, BP and RP; outcome against the class table's period: match, harmonic (1/2, 2, and for eclipsing binaries the orbital period's 1/2 counted as harmonic), other. This measures agreement with Gaia's own pipelines, not truth; reported per class.
5. Scanning-law aliases. From experiments 1 and 2, the distribution of best frequencies, and the fraction within 0.002 d^-1 of a precession comb frequency (as in the PoC) and within 0.01 d^-1 of 4 and 8 d^-1, against the fraction expected for frequencies uniform over the grid.
6. Chance coincidence with a ZTF period. From experiments 1 and 2: the probability that a best period falls within 2% of a reference period, or of its half or double, for reference periods drawn from the candidates' P_ref list (`known_candidate_ids` periods); with and without a log10 FAP cut. This is the false-match rate the candidates' Gaia matches are to be judged against.
7. Flags and errors (`constant`). Per source: fraction of rows removed by the row filters; median of |m - median| over median `g_flux_error`-derived magnitude error, to measure the documented error underestimate; counts of non-zero values in the per-epoch flag columns present in the schema.

## Decisions the pilot informs (made in `plan-main.md`, not here)

- Sample sizes for the main experiment, from the pilot's spread.
- A threshold on log10 FAP for Gaia, chosen from experiments 1 and 2.
- Whether a separate version (for example `periods2` with the scanning-law comb masked, or with renormalised errors) is worth testing. A new version is new code with its own tests and is compared with `periods2` on samples drawn with another hash prefix.
- The rule for when a Gaia period match counts as independent support.

## Recorded

`evidence/pilot-*.json` per experiment (per-source results, seeds, sample ids), `report-pilot.md`. Negative and failed results are kept. Run under `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Credit: ESA/Gaia/DPAC.
