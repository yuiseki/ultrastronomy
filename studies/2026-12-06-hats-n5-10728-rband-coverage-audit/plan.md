# Exploratory r-band coverage diagnostic plan

- **Date:** 2026-12-06.
- **Question:** Why did p651's frozen extraction find 0 r-band objects with at least 20 clean epochs when the post-hoc positional histogram counted many `filterid=2` rows near its center?
- **Scope:** One rectangle only, RA 239.7–241.0°, Dec −31.9 to −30.6°, in the already-downloaded HATS partition `[5,10000,10728]`. The region covers the p651 cone and the position bins used to locate it. No other partition or external service is queried.
- **Procedure:** For each `filterid=2` object row in the rectangle, stream the HATS `hmjd`, `mag`, `magerr`, and `catflags` arrays. Count per 0.1° position bin: catalogue rows, epochs with non-null finite time/magnitude/error, epochs passing `catflags == 0` and the p650 cutoff `hmjd < 61041`, objects with at least 20 and 100 such epochs, and objects with at least 100 epochs and median magnitude 15.5–18.2. Match the p651 row cleaning and median convention. Do not compute periods, FAP, candidate scores, or object-level output.
- **Interpretation limits:** This is a post-hoc diagnostic of one partition rectangle selected after p650/p651 found zero eligible r-band curves. It diagnoses observed catalogue/data-quality attrition only; it cannot establish a survey-wide defect or an astrophysical absence.
- **Reproduction/resource bound:** `reproduce.py` uses the existing `ULTRA_HATS_DIR`; any HATS read runs under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Output contains aggregate bin counts only, not source identifiers or raw measurements.

The diagnostic plan is committed before its bounded HATS query.
