# HATS exploratory search p661

## Question and selection

Do any clean ZTF DR24 r-band light curves in a previously unsearched small cone in NESTED HEALPix partition `[5, 0, 363]` meet the existing frozen periodic-signal flag rule?

The center `(RA, Dec) = (70.28°, +42.14°)` was selected using registry geometry alone: it is the greatest-clearance point on a 0.02° grid over RA 69.00–71.10° and Dec +42.00–+43.20° within Npix 363, among positions whose 0.06° cone remains in that pixel and which the registry accepts with a 0.005° margin. Its sampled clearance from the nearest prior patch boundary is about 0.078°. The center and 72 perimeter samples must remain in `[5, 0, 363]`, and the exact registry overlap check must pass before reading light curves. This is a targeted gap-filling exploratory sample, not a random sky sample.

## Frozen selection and analysis

- Data: only the existing local ZTF DR24 HATS `lc` partition `[5, 0, 363]`; set `ULTRA_HATS_DIR` to the path already provided by the maintainer. Do not download a partition or query a remote service.
- Cone: center `(70.28°, +42.14°)`, radius `0.06°`.
- Use the frozen `periods2` implementation. Select r band (`filterid=2`), `catflags == 0`, finite time/magnitude/error values, observations before HMJD 61041, at least 100 clean epochs, and median r magnitude 15.5–18.2 inclusive. Use g band only for the already-defined cheap local corroboration; it is not independent validation.
- Patch index: 661. Decide survival only with `alpha_spending_log10_fap_threshold(661, n_eligible)`, equivalently `log10(FAP) < -5 - log10(661*662) - log10(max(n_eligible,1))`. Also record the cumulative Bonferroni threshold descriptively.
- Apply only existing local checks to threshold survivors: daily/lunar alias and schedule triage, brighter-neighbour check, and g-band period match. Do not change period search code or tune thresholds.
- Set offline mode for this run. Do not attempt catalogue lookups in the HATS job; if any signal survives local triage, retain novelty as `insufficiently_checked` unless the full VSX, SIMBAD and unrestricted VizieR workflow completes separately. Do not enqueue ATLAS while novelty is incomplete.

## Reproducibility and stop rules

Commit this plan before reading the target cone's HATS time series. Record exact counts, thresholds, runtime, resource scope and result, including a zero-eligible or negative result. If geometry validation fails or the explicit local partition is absent, stop without downloading or substituting a dataset. Run the HATS read and all period calculations under `MemoryMax=8G`, `MemorySwapMax=0`, and `CPUQuota=400%`.
