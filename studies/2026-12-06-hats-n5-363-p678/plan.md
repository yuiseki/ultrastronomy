# Exploratory HATS patch p678 plan

- **Date / sequential index:** 2026-12-06 / `k=677`; the canonical registry contains 676 completed patches.
- **Question:** does a fresh, non-overlapping cone in the existing HATS NESTED pixel `[5,0,363]` contain a source passing the frozen `periods2` screen and existing local triage?
- **Selection:** geometry-only scan of RA 69.00–71.00°, Dec +41.50–+43.00° on a 0.02° grid, using only `ang2pix_nest` and the registry. Of 105 centers whose center and 72 points at 5° intervals on the 0.03° boundary remain in pixel 363 and which have no prior overlap using a 0.005° buffer, maximum minimum clearance selects `(RA, Dec)=(71.00°, +42.66°)` with 0.0239109° clearance after both cone radii and buffer. No time-series values were read for this selection. The exact partition file was checked for existence at the already configured HATS store.
- **Frozen input/filter:** `lc/dataset/Norder=5/Dir=0/Npix=363/part0.snappy.parquet`; filterid 2, `catflags == 0`, HMJD < 61041, at least 100 clean r epochs, median r in [15.5,18.2]. Clean g rows are used only by the existing triage.
- **Decision rule:** unchanged `periods2`, alias/schedule, brighter-neighbour and clean-g period-match checks. For eligible count `n`, only survival threshold is `log10(FAP) < -5 - log10(677 × 678) - log10(max(n,1))`. No post-read threshold, algorithm, range, or sample changes.
- **External actions:** `ULTRA_OFFLINE=1`; no external catalogues, PS1, or ATLAS calls. Surviving candidates remain `insufficiently_checked` absent complete novelty evidence.
- **Stop/limits:** one cone only, no retry or raw time-series persistence. This adaptive geometry-selected sample is not representative of the full population. `periods2` FAP is not calibrated for correlated HATS data.
- **Reproducibility/resources:** script copied from p677 with only patch ID and fixed center changed. Commit plan/script before HATS read; execute within 8 GiB memory, zero swap and 400% CPU limits.
