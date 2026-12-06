# HATS exploratory search p663

## Question and selection

Do clean ZTF DR24 r-band light curves in an unsearched cone within the locally available NESTED HATS partition `[5, 0, 363]` meet the frozen periodic-signal rule?

Using only registry geometry and the HATS HEALPix tiling (no light-curve data), a 0.01° grid across RA 69.00–71.10° and Dec +41.50–+43.20° selected `(69.82°, +43.18°)` as the greatest-clearance position for a 0.04° cone whose center and 72 sampled perimeter points remain in Npix 363 and whose exact overlap check passes with a 0.005° margin. Estimated minimum boundary clearance is 0.03430°. This samples a remaining northwestern corner of the same targeted pixel; it is not random sky coverage. Recheck geometry before querying and stop if validation fails.

## Frozen selection and analysis

- Read only the existing local ZTF DR24 HATS light-curve partition `[5,0,363]`, with `ULTRA_HATS_DIR` explicitly set to the existing store. Do not download or query external services during this search.
- Cone center `(RA, Dec)=(69.82°, +43.18°)`, radius `0.04°`.
- Use frozen `periods2`; r band (`filterid=2`), `catflags == 0`, finite time/magnitude/error, HMJD < 61041, at least 100 clean epochs and median r magnitude 15.5–18.2 inclusive. Use g-band measurements only for existing local corroboration, not independent validation.
- Patch index 663. A star survives only if `log10 FAP < alpha_spending_log10_fap_threshold(663, n_eligible)`, equivalently `-5 - log10(663*664) - log10(max(n_eligible,1))`. Record the cumulative Bonferroni threshold descriptively.
- Apply existing local alias/schedule, brighter-neighbour and g-band checks only. No algorithm or threshold changes.
- Offline mode; any survivor remains `insufficiently_checked` pending VSX, SIMBAD and unrestricted VizieR checks. Do not request ATLAS before novelty eligibility.

## Reproducibility and limits

Commit this plan and frozen reproduction script before reading time series. Record counts, thresholds, runtime, resource scope, triage and negative results. Run every HATS read and period computation inside `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. This small geometry-selected field cannot represent the wider Npix or sky population.
