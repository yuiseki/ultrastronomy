# Preregistered follow-up: cadence alias suppression of real periods

**Date:** 2026-12-05 UTC  
**Status:** prospective plan for a future raw-time-series analysis; no light curves were inspected for this plan. Any analysis after the historical patch summaries is explicitly exploratory.

## Hypothesis

The repeated best period near 0.19956 d (5.011024 cycles/day) in high-flag patches is consistent with a strong observing-window alias just beyond the frozen `periods2` daily-frequency mask. Because `periods2` reports the strongest peak, this alias may displace a genuine stellar period from the reported best period and reduce real-variable recovery. This is a hypothesis, not a finding that any flagged source is variable.

## Frozen data and sample

- Primary set: every ZTF DR24 r-band object in the committed flagged-object summaries for patches p020, p089, p090, p137, and p166 whose recorded best period lies within 2% of 0.2 d.
- Cadence controls: the five distinct controls selected in the committed `2026-12-05-control-reselection` analysis (p120, p016, p178, p149, p126), with all eligible sources at least 100 epochs and the same recorded quality filter. They are broad comparative controls, not same-field controls.
- Use only the exact local HATS partitions for those listed patches. Record effective path configuration, source partition identifiers, timestamps, magnitude/error arrays' source and hashes. Do not start a bulk download. If exact partitions are unavailable, stop the raw-data portion and report the access gap.

## Fixed analysis

1. With the frozen `periods2` code unchanged, compute the sampling-window spectrum from the actual observation timestamps for each source and compare its peaks to the 5.011024 cycles/day alias and the reported periodogram peak. Record cadence and time baseline.
2. Recompute the original periodogram from the local raw time/magnitude/error rows as an integrity check against the committed summary where possible. Report discrepancies; do not change historical records.
3. For each primary source, record the top 10 unmasked periodogram peaks and their relation to daily, lunar, and 5/day frequencies. Measure residual autocorrelation and robust outlier fraction without using either as an exclusion criterion.
4. Run a prospective injection/recovery grid on the real per-source timestamps and heteroscedastic errors, keeping the `periods2` implementation and thresholds frozen. Inject sinusoidal peak-to-peak amplitudes of 2, 4, and 8 times the source's median quoted magnitude error at periods 0.25, 0.5, 1, 2, 3, 5, and 10 days. Use 200 fixed-seed realizations per source/grid cell. Report recovery at the injected period (within 1%), harmonic recovery, and alias capture within 2% of 0.2 d, with binomial intervals and the 1/200 empirical resolution. These finite simulations do not validate the extreme FAP tail.
5. Where enough epochs exist, make a secondary time-block bootstrap null (contiguous blocks of 5 observations, 200 fixed-seed replicates) and label it exploratory; preserve observed timestamps and measurement uncertainties. Do not interpret a small simulated FAP floor as a tail validation.
6. Compare primary and control groups descriptively, stratified by median magnitude and number of epochs. State the regional/selection limitations. No algorithm or threshold change is authorized by this plan.

## Interpretation and stopping rules

- Evidence that the observing window has a peak near 5/day and that injections at other periods are preferentially recovered at that alias would support the *mechanism* that cadence can suppress true-period recovery. It would not establish variability in any real target.
- No window peak or no excess alias capture weakens this specific explanation only; it does not rule out detector, photometric, time-correlated or extraction effects.
- Keep every tested object, including null results. No candidate state changes, external requests, or discovery claims follow from this analysis alone.
- If the frozen software, sample, grid, or exclusions need to change, create and commit a new plan before reading the affected data.
