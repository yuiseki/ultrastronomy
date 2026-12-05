# HATS exploration patch p500

- Date: 2026-12-05 UTC.
- Mode: exploratory continuation from completed patch p499; registry contains 499 patches and 56,885 eligible light-curve searches before this run.
- Selection: fixed seeded selector (seed 500), radius 0.04 degrees; chose Norder=5, Dir=0, Npix=363, center RA=71.17154382939707°, Dec=+42.99014563875035°. Registry geometry overlap check accepts this cone. Candidate outcomes and target light-curve values were not used for selection. The 0.04-degree selector is geometry-conditioned after the documented bounded-selector issue and is not a representative sky sample.
- Data: reuse local ZTF DR24 HATS partition `hats/ztf_dr24/lc/dataset/Norder=5/Dir=0/Npix=363/part0.snappy.parquet`; no download.
- Selection: r-band, `catflags == 0`, HMJD < 61041, at least 100 good epochs, median magnitude 15.5–18.2. Search with frozen `periods2` v2 and its existing masks. Use sequential threshold for k=500 and this patch's eligible count: `-5 - log10(500*501) - log10(max(n,1))`.
- Triage: existing alias, brighter-neighbour, clean g-band and catalogue checks, unchanged. An incomplete unrestricted VizieR all-catalogue check remains `insufficiently_checked`, and blocks ATLAS and novelty claims. No external time-series data or algorithm changes.
- Scope: this is an exploratory finite local-data search. Record all outcomes; no population-wide inference or discovery claim.

This plan and its reproduction code are committed before loading the target cone's light curves.
