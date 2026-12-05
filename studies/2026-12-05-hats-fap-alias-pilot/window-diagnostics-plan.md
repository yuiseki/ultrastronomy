# Supplemental fixed-frequency window diagnostic

- Date: 2026-12-05 UTC.
- Status: retrospective exploratory completion of an output field explicitly named in the original pilot plan. The pilot outcomes have already been inspected; this is not confirmatory and cannot change candidate states or the frozen search.
- Deviation: the original runner completed the 1,000 null and 600 injection searches but its `window` output omitted direct daily and lunar frequency values requested in `plan.md`. This supplemental plan records only those missing timestamp-window diagnostics and the already named 5.011024 cycles/day alias.
- Fixed sources: primary objectid `488208100012315` in Npix 7605; controls `482204300023833`, `482204300006289`, `430213200012240`, and `430213200001668` in Npix 7831. These are the exact five sources stored in the completed pilot result; no reselection is allowed.
- Data: reuse only the two exact local Parquet partitions, clean r-band epochs (`filterid=2`, `catflags=0`, finite HMJD < 61041), and no other columns than timestamps/flags. No download.
- Statistic: for each source compute the normalized timestamp-window power `|sum(exp(2π i f t))|²/N²` at 1 cycle/day, `periods2.F_MOON`, 5.011024 cycles/day, and 2 cycles/day; also find the local maximum within ±2% of 5.011024. Frequencies are fixed before this supplemental read. No periodogram values, magnitudes, errors, candidates, or external catalogues are queried.
- Retention: aggregate powers, counts, fixed frequencies, code hash, and partition hashes only. No timestamps or source rows are written.
- Interpretation: fixed-cadence window diagnostics are not a test of real astrophysical variability and cannot establish that aliases caused a historical miss. No algorithm modification is authorized.
