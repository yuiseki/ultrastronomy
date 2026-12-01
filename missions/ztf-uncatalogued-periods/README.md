# Mission: `ztf-uncatalogued-periods`

Stage 2 (Discovery) mission specified in `docs/discovery.md`.

> **Readiness gate**: Do not run a confirmatory discovery search with this mission until `ztf-known-periods-v2` meets criteria 1 through 4 in `docs/discovery.md`.

## Question

Among ZTF r-band stars of median magnitude 13.5 to 19.0 with at least 100 epochs (before `2026-01-01`) that have no AAVSO VSX entry (`oid <= 10800000`) within 5 arcseconds, which show a periodic signal under version 2 of the period search (`periods2.best_periods`) below `10^-threshold` (set in `plan.json` to account for the number of stars searched), and survive the pre-registered automatic rejection checks?

## Automatic rejection checks (pre-registered)

Every flagged star is written into `candidates.json`, starting at `flagged`, and evaluated against four automatic checks in order:

1. `insufficient_data`: fewer than 100 epochs in the r-band light curve.
2. `alias_or_schedule`: detected period lies within 2% of an integer cycle-per-day frequency or of a lunar alias (`n ± 1/29.530589` cycles/day), or inside `periods2.masked`.
3. `catalogued`: a VSX entry (`oid <= vsx_max_oid`) lies within 30 arcseconds.
4. `neighbour_or_blend`: a brighter ZTF source in the same cone lies within 5 arcseconds.

Stars failing any check move to `rejected` with the recorded reason and computed evidence. Stars passing all four move to `candidate`. Zero surviving candidates is a valid result.

## Cross-match policy for Chen et al. (2020)

Chen et al. (2020, ApJS 249, 18, *The Zwicky Transient Facility Catalog of Periodic Variable Stars*, VizieR `J/ApJS/249/18`) lists 781,602 periodic variable stars derived from ZTF DR2 down to $r \sim 20.6$, a large fraction of which were imported into VSX (`ZTF J...`).

- **During a run**: Only IRSA and VSX (cut at `vsx_max_oid`) are queried, keeping every run offline-recomputable without adding a third external service to the compute lock.
- **During validation (`studies/`)**: Any star in `candidates.json` that reaches `candidate` **must** be cross-matched against Chen et al. (2020) (`J/ApJS/249/18/table2`, 5 arcsecond radius) in the separate follow-up study. A match in Chen et al. (2020) counts as `rejected` with reason `catalogued`.

## Wording

Use only the states defined in `docs/discovery.md`: `flagged`, `candidate`, `rejected`, `unresolved`, `independently_supported`. Never describe a run's output as "discovered", "new variable", or "confirmed".
