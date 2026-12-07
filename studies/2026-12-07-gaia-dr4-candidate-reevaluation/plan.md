# Gaia DR4 re-evaluation of every exploration candidate

- Date: 2026-12-07. Plan committed before any row of the local Gaia DR4 store is read for these objects. Rows of five of them (HQ-001 to HQ-005) were read over HTTP in `studies/2026-12-07-gaia-dr4-poc/`; for those five this study is a repeat on local files, and is marked so.
- Mode: exploratory. Records Gaia DR4 evidence per object on four separate axes. Moves no state (see "What can change").
- Data: the local store of `studies/2026-12-07-gaia-dr4-local-store/` (13 regions), read through `ultrastronomy.gaia_dr4`. Nothing is requested from an external service.

## Objects (fixed)

The 111 ids of `known_candidate_ids` in `studies/exploration-registry.json` at commit `628b8b1`, with:

- position, ZTF r period `period_r`, `log10_fap_r`, g-band result: from the `flagged_objects` entry of the patch's `evidence/discovery-summary.json` (109 ids); for `ZTFDR-430213200005392` and `ZTFDR-415210200007574`, from the committed records that state them (HQ-001: the J2000 position in `HUMAN_QUEUE.md` and the period of `studies/2026-12-01-ztfdr-430213200005392-catflags0/report.md`, 0.634616 d; the other: `studies/2026-12-06-hats-n5-10239-p679/`). An id without a position in a committed record is reported and not matched.
- current scientific state: the latest history step, by time, over every `candidates.json` that lists the id.

Priority in the report (not in the computation): the p146 target `Gaia DR3 4281707018268524928` and its neighbour `4281707018265731072`; the p660 short-period signals (`ZTFDR-702215300023357`, `ZTFDR-1742207300014820`, `ZTFDR-702215300026204`).

## Steps

1. Physical objects. Ids whose positions lie within 1.5" of each other are one object (single-linkage). Each object's position is the mean of its ids' positions; its reference period P_ref is the ZTF r period of the id with the lowest `log10_fap_r`. Ids of one object whose periods differ by more than 2% (allowing 1/2 and 2) are listed as a conflict.
2. DR4 counterpart. `gaia_dr4.cone(object position, 5")` on local `GaiaSource`. The primary counterpart is the nearest source if within 1.5"; otherwise the object is `no_counterpart_within_1.5arcsec`. Every source within 5" is kept as a neighbour, with distance, G, BP-RP, and proper motion. An object outside the store's regions is `not_in_store` (not absent from DR4). The DR3 id comes from local `Dr3Neighbourhood` rows with `probable_match` true for the DR4 id; several or none are reported as they are.
3. DR4 catalogue values, from local files, for the primary and every neighbour: `AllSourceFlags` (`has_epoch_photometry`, `phot_variable_flag`, `phot_variable_score`, `phot_variable_best_class`); `VariClassifierResult` (each classifier's best class and probability, `Ovr` first); `VariSummary` (`in_vari_*`, numbers of selected epochs); the period column of each class table the source is in (`VariEclipsingBinary`, `VariRotationModulation`, `VariRrlyrae`, `VariCepheid`, `VariLongPeriodVariable`, `VariShortTimescale`; frequencies converted to periods); `SpuriousSignal` (`phot_g_freq` and its FAP, `phot_g_scanangle_sig24`, `phot_g_corr_ipd`, `phot_g_corr_exf`). Column names are those of the schemas recorded in the store study.
4. Periods in DR4 epoch photometry, for the primary and for every neighbour with `has_epoch_photometry`, each band separately, exactly as in `studies/2026-12-07-gaia-dr4-poc/plan.md` ("Analysis (fixed)"): rows with finite time and finite positive flux (G also `g_n_obs > 0`); magnitude `-2.5 log10(flux)`, median subtracted; no flux errors; unchanged `periods2.best_period`, at least 50 points; match within 2%, harmonic for P_ref/2 and 2 P_ref; power and rank at 1/P_ref; scanning-law flags (precession comb within 0.002 d^-1 for |m| <= 6, |n| <= 10; 4 and 8 d^-1 within 0.01 d^-1); `periods2` FAP reported, not interpreted.
5. Attribution, for objects with a G-band `match` or `harmonic` in any source: which sources within 5" show it, with their G and distance. When more than one does, the brighter-in-G is not assumed to be the variable; the report lists them.

## Per-object output (machine-readable)

`evidence/objects.json`: for each physical object, its ids, position, P_ref, current scientific state, and four separate blocks:

- `gaia_period` (independent-survey evidence): per source and band, n, best period, class, FAP, rank at 1/P_ref, flags.
- `gaia_catalogue` (novelty evidence): flags, classes, class-table periods, `phot_g_freq`, and whether a published DR4 period agrees with P_ref within 2% (or 1/2, 2).
- `attribution`: the sources within 5" and which of them show P_ref.
- `unchanged_states`: scientific state, novelty and external registration as currently recorded, copied, not changed.

`evidence/summary.json`: counts per outcome, and the list of objects whose G band matches and is not flagged by the scanning-law test ("Gaia-consistent").

## What can change

- Scientific support: nothing in this study. Whether a Gaia `match` counts as independent support depends on the false-match rate of `periods2` under Gaia sampling, which `studies/2026-12-07-gaia-dr4-periods2-evaluation/` measures. The criterion is fixed there, in a committed plan, before it is applied to these objects in a separate study.
- Novelty: an object for which DR4 publishes a variability class gets `prior_automated_classification` as evidence; a published DR4 class-table period agreeing with P_ref is `prior_period_or_paper`. The novelty status in `HUMAN_QUEUE.md` and the registry is updated in a separate commit after the report. No DR4 entry is not novelty.
- External registration: not changed. Nothing is submitted; no ATLAS request.
- Negative results (no match, no counterpart, not in store) are recorded with the rest.

Run under `systemd-run --user --scope -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`. Credit: ESA/Gaia/DPAC.
