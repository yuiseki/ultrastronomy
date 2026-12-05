# Retrospective control-selection correction — locked plan

**Date:** 2026-12-05 UTC  
**Status:** retrospective exploratory reanalysis of already inspected patch summaries. This does not replace or erase the original reliability audit.

## Question

How does the anomaly-patch flag-rate contrast change when control eligibility follows the originally stated comparison dimensions without the implementation's extra outcome-dependent flag-rate cap, and when controls are restricted to the sequential-threshold era?

## Frozen selection and analysis

- Target patches: p020, p089, p090, p137, and p166, as in the reliability follow-up.
- Controls are selected from completed `periods2` patches with the exact registry `quality_filter` string `catflags == 0, r=[15.5,18.2]` and eligible counts within a factor of two of the paired target.
- Restrict controls to patch indices >= 14 because the sequential alpha-spending threshold began at p014. This makes threshold-era selection comparable; it does not imply all other pipeline properties are identical.
- Select distinct controls greedily in target order by nearest recorded sky centre; ties by patch id. Do not filter on the observed flag rate. If no eligible control exists, report that target as unmatched; do not relax the rule.
- After selection is fixed from registry metadata, read only the committed `discovery-summary.json` files named by the selected controls and targets. Calculate pooled and per-patch counts/rates and Wilson 95% intervals. Compare with the original five-control result as a sensitivity analysis.

## Limits

This is post hoc and exploratory: the target flags, original controls, and their outcomes have already been inspected. It is not a confirmatory test, does not establish causation, and uses summary-level outputs rather than raw time series. Sky-region, field, cadence, and selection effects remain. No historical report or result is rewritten; the addendum cites both analyses and preserves the original result.
