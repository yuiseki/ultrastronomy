# HATS exploratory search p662

## Question and selection

Do clean ZTF DR24 r-band light curves in an unsearched cone within the already available NESTED HEALPix partition `[5, 0, 363]` pass the existing frozen periodic-signal rule?

Using only the exploration registry geometry (no light-curve data), a 0.01° grid in RA 69.00–71.10° and Dec +41.50–+43.20° selected center `(70.80°, +42.24°)` as the greatest-clearance point among grid positions whose center and 72 sampled perimeter points remain in Npix 363, and whose 0.06° cone passes the registry overlap check with a 0.005° buffer. The estimated minimum boundary clearance from prior cones is 0.01996°. This is a targeted small gap in the same observed pixel as p660/p661, not a random sky sample. Before querying the target cone, reproduce the pixel and overlap checks; stop if either fails.

## Frozen selection and analysis

- Read only the existing local ZTF DR24 HATS light-curve partition `[5, 0, 363]`, with `ULTRA_HATS_DIR` explicitly set to the existing local store. Do not download data or contact external services during the search.
- Cone: center `(RA, Dec) = (70.80°, +42.24°)`, radius `0.06°`.
- Use the frozen `periods2` implementation. Select r band (`filterid=2`), `catflags == 0`, finite time/magnitude/error values, HMJD < 61041, at least 100 clean epochs and median r magnitude 15.5–18.2 inclusive. Use g-band curves only for the existing local corroboration checks; they are not independent validation.
- Patch index is 662. Decide survival only with `alpha_spending_log10_fap_threshold(662, n_eligible)`, equivalent to `log10(FAP) < -5 - log10(662*663) - log10(max(n_eligible,1))`. Record the cumulative Bonferroni threshold descriptively.
- Apply only the existing local alias/schedule, brighter-neighbour and g-band checks. Do not modify `periods2`, tune thresholds or substitute another algorithm.
- Run in offline mode. Any survivor retains novelty `insufficiently_checked` until unrestricted VSX, SIMBAD and VizieR searches complete separately. Do not request ATLAS while novelty remains incomplete.

## Reproducibility and limits

Commit this plan and its frozen reproduction script before reading the target time series. Record source counts, eligible count, thresholds, runtime, resource scope, local triage and any negative result. All HATS reads and period calculations run inside `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. This geometry-selected patch does not estimate an all-sky variable-star rate.
