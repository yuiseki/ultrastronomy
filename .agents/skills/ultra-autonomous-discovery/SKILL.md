---
name: ultra-autonomous-discovery
description: Use when running continuous, non-blocking Exploratory Discovery and multi-stage candidate validation on ZTF DR24 HATS partitions while tracking explored sky regions, cumulative multiple-testing trials, prior literature/catalogues, and human-gated actions in HUMAN_QUEUE.md.
---

# Continuous Autonomous Astronomical Exploration

## When to use

Use this skill when carrying out ongoing Exploratory Discovery of periodic variable stars across unexplored ZTF DR24 HATS sky regions without blocking on human-gated actions (such as ATLAS Forced Photometry requests or AAVSO VSX submission reviews).

Never conflate these four orthogonal states:

| Axis | Allowed Values / Meaning | Where Recorded |
|---|---|---|
| **1. Scientific support state** | `flagged`, `candidate`, `unresolved`, `independently_supported`, `externally_confirmed`, `rejected` | `studies/<study>/candidates.json` (`uv run ultra candidates`) |
| **2. Prior literature status** | `not_found_in_searched_catalogues`, `prior_automated_classification` (e.g. Arévalo+ 2026 without period), `prior_period_or_paper` | Study `report.md` & `evidence/` |
| **3. External registration status** | `not_registered_in_vsx_simbad`, `registered_in_vsx`, `registered_in_simbad` | Study `report.md` & `HUMAN_QUEUE.md` |
| **4. Human queue status** | `pending_human`, `in_progress`, `completed`, `declined` | `HUMAN_QUEUE.md` |

## Inputs

- `studies/exploration-registry.json` (explored patches, cumulative trials, known candidate IDs, checkpoints)
- Local ZTF DR24 HATS Parquet partitions (prefer already-downloaded partitions before fetching new ones)
- `HUMAN_QUEUE.md` (existing human-gated queue items)
- `docs/discovery.md` and `docs/aavso-vsx-requirements.md`

## Tools and data

- `src/ultrastronomy/exploration_registry.py` (`ExplorationRegistry`, `PatchRecord`, `check_overlap`, `bonferroni_log10_fap_threshold`)
- `src/ultrastronomy/periods2.py` and `src/ultrastronomy/mission_discovery.py` (frozen search and alias filters)
- Local ZTF DR24 HATS (`catflags == 0`), DuckDB, bounded `ProcessPoolExecutor` under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`
- External read-only public services (rate-limited, cached): live unrestricted AAVSO VSX, SIMBAD CfA TAP mirror, VizieR CfA mirror (targeted variability tables + unrestricted 5" all-catalogue inventory), Gaia DR3, Pan-STARRS1 DR2, Legacy Surveys DR10, arXiv / OpenAlex APIs
- Related skills: `ultra-follow-up`, `ultra-atlas-photometry`, `ultra-periods`, `ultra-prior-work`

## Procedure

1. **Select unexplored patch & lock plan**: Check `ExplorationRegistry.check_overlap`; prefer local Parquet partitions; write `studies/<date>-<slug>/plan.md` fixing sky cone, `catflags == 0`, `n_points >= 100`, `13.5 <= r_med <= 19.0`, `periods2`, and both patch-level and cumulative Bonferroni thresholds.
2. **Cheap local screening first**: Run parallel `periods2` with checkpointing; apply zero-network triage (`near_alias_2pct`, brighter ZTF neighbour within `5"`, and local ZTF `g`-band `catflags == 0` period consistency) before making any external network call.
3. **Prior-literature & catalogue cross-check**: For survivors, query unrestricted live VSX (`60"`, no `max_oid`), SIMBAD (`15"`), VizieR targeted variability tables, and the unrestricted `5"` VizieR all-catalogue inventory. Reject stars with known catalogued periods; for unperiodized automated classifications (e.g. Arévalo+ 2026), keep only if period/physical characterization adds clear scientific value and never claim discovery priority.
4. **Gaia DR3 identification & anonymous independent validation**: Resolve Gaia DR3 astrometry, CMD, `RUWE`, neighbours (`30"`), and check anonymous archives (PS1 DR2, NEOWISE-R, TESS sectors). Keep state `unresolved` unless independent time-series photometry recovers the period.
5. **Queue human actions without blocking**: Append ATLAS Forced Photometry requests or VSX review dossiers to `HUMAN_QUEUE.md` with exact URLs and inputs; never submit externally, create accounts, or wait for human response before advancing to the next patch.
6. **Persist & advance**: Save `candidates.json`, `report.md`, `evidence/`, and update `studies/exploration-registry.json` and `studies/EXPLORATION_LEDGER.md`.

## Success

- Non-overlapping sky patch explored with `catflags == 0` and reproducible `reproduce.py`.
- All flagged stars (including rejections and null results) recorded in `candidates.json` (`uv run ultra candidates` passes).
- Cumulative trials and Bonferroni threshold updated in `studies/exploration-registry.json`.
- Any human-gated follow-up appended cleanly to `HUMAN_QUEUE.md` without conflating the four orthogonal states.

## Typical failures

- **Forgetting the VizieR all-catalogue inventory**: Misses recent ML variability tables (such as Arévalo et al. 2026 `J/A+A/705/A247/catalog`) not listed in classical VSX/GCVS tables.
- **Skipping cheap local filters before external calls**: Wastes network budget on aliases and single-band artefacts.
- **Unbounded DuckDB / multiprocessing**: Always run under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`.
- **Conflating states**: Recording `independently_supported` from ZTF `g`+`r` alone, or claiming novelty solely from VSX absence.

## Verification

- `uv run ultra candidates studies/<study>/candidates.json` exits 0 (`ok`).
- `uv run pytest -q` passes (including `tests/test_exploration_registry.py` and `tests/test_skills.py`).
- Existing studies and locked compute files remain unmodified (`git diff` check).

## Example

1. Confirm `hats-n5-7831-p001` (`ra=244.266, dec=+0.701, r=0.15°`) is recorded in `studies/exploration-registry.json`.
2. Select non-overlapping `hats-n5-7831-p002` (`ra=244.800, dec=+1.200, r=0.20°`) inside the already-downloaded `Npix=7831` Parquet file.
3. Run parallel `catflags == 0` `periods2` screening -> filter aliases and check local `g`-band -> query live VSX, SIMBAD, VizieR inventory, Gaia DR3, and PS1 DR2 -> save study, update registry, append any strong `unresolved` candidate to `HUMAN_QUEUE.md` for human-approved ATLAS photometry, commit & push, and continue.
