---
name: ultra-autonomous-discovery
description: Use when running continuous, non-blocking novelty-first breadth-first Exploratory Discovery across ZTF DR24 HATS partitions while tracking explored regions, cumulative trials, early prior-literature screening, candidate priority ranking, and human-gated actions in HUMAN_QUEUE.md.
---

# Continuous Autonomous Astronomical Exploration (Novelty-First Breadth-First)

## When to use

Use this skill when searching unexplored ZTF DR24 HATS sky regions for high-novelty periodic variable-star candidates without blocking on human-gated actions. Because AAVSO VSX limits first-time contributors to **one submission until approval**, use **priority-based breadth-first exploration** rather than depth-first exhaustion of a single candidate.

Never conflate these four orthogonal states:

| Axis | Allowed Values / Meaning | Where Recorded |
|---|---|---|
| **1. Scientific support state** | `flagged`, `candidate`, `unresolved`, `independently_supported`, `externally_confirmed`, `rejected` | `studies/<study>/candidates.json` (`uv run ultra candidates`) |
| **2. Prior literature status** | `not_found_in_searched_catalogues`, `prior_automated_classification` (e.g. Arévalo+ 2026 without period), `prior_period_or_paper`, `insufficiently_checked` | Study `report.md` & `evidence/` (never treat `insufficiently_checked` as unreported) |
| **3. External registration status** | `not_registered_in_vsx_simbad`, `registered_in_vsx`, `registered_in_simbad` | Study `report.md` & `HUMAN_QUEUE.md` |
| **4. Human queue status** | `pending_human`, `on_hold`, `in_progress`, `completed`, `declined` | `HUMAN_QUEUE.md` |

## Inputs

- `studies/exploration-registry.json` and `studies/EXPLORATION_LEDGER.md` (explored patches, cumulative trials, novelty-ranked candidates, checkpoints)
- Local ZTF DR24 HATS Parquet partitions (prefer already-downloaded partitions before fetching new ones)
- `HUMAN_QUEUE.md` (active and on-hold human-gated items)
- `docs/discovery.md` and `docs/aavso-vsx-requirements.md`

## Tools and data

- `src/ultrastronomy/exploration_registry.py` (`ExplorationRegistry`, `PatchRecord`, `check_overlap`, `bonferroni_log10_fap_threshold`)
- `src/ultrastronomy/periods2.py` and `src/ultrastronomy/mission_discovery.py` (frozen search and alias filters)
- Local ZTF DR24 HATS (`catflags == 0`), DuckDB, bounded `ProcessPoolExecutor` under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`
- External read-only public services (rate-limited, cached): live unrestricted AAVSO VSX (`60"`, no `max_oid`), SIMBAD CfA TAP (`15"`), VizieR CfA mirror (targeted variability tables + unrestricted `5"` all-catalogue inventory), Gaia DR3, Pan-STARRS1 DR2, Legacy Surveys DR10
- Related skills: `ultra-follow-up`, `ultra-atlas-photometry`, `ultra-periods`, `ultra-prior-work`

## Breadth-First Exploration Order

1. **Wide candidate extraction**: Select a strictly non-overlapping unexplored patch (`check_overlap`), fix `plan.md` with `catflags == 0`, `n_points >= 100`, `13.5 <= r_med <= 19.0`, `periods2`, and patch + cumulative Bonferroni thresholds. Run parallel `periods2` with checkpoints across hundreds to thousands of stars.
2. **Cheap local screening**: Immediately apply zero-network checks (`near_alias_2pct`, brighter ZTF neighbour within `5"`, and local ZTF `g`-band `catflags == 0` period consistency).
3. **Early prior-literature & Gaia screening (before deep follow-up)**: For local survivors, run Gaia DR3 astrometry/neighbour check (`30"`), unrestricted live VSX (`60"`), SIMBAD (`15"`), targeted VizieR variability tables, and the unrestricted `5"` VizieR all-catalogue inventory (to catch automated ML catalogues like Arévalo et al. 2026 early).
4. **Priority ranking for novelty**: Rank verified candidates by:
   - (a) **No prior variability, period, or classification found** across live VSX, SIMBAD, targeted variability catalogues, and VizieR `5"` all-catalogue inventory (never treat unverified candidates as unreported)
   - (b) **Clear multi-band periodic signal** (`catflags == 0` ZTF `r` + `g` consistent at `P`, `P/2`, or `2P`)
   - (c) **Low alias/blending risk** (far from daily/lunar aliases, isolated in Gaia DR3 within `7"`–`17"`)
   - (d) **Ease of independent validation** (suitable brightness `12–17.5 mag` and declination for ATLAS `c`/`o`, TESS, or ASAS-SN)
   - (e) **Relatively clear physical classification** (CMD position, morphology, colour)
5. **Selective deep follow-up & non-blocking ATLAS machine queue**: Reserve detailed physical characterization, archival cutouts, and independent-archive validation for top-ranked novelty candidates. Once a candidate passes novelty screening and ZTF `catflags == 0` quality/period verification, lock its ATLAS validation `plan.md`, submit a deduplicated ATLAS Forced Photometry request via `src/ultrastronomy/atlas_queue.py`, record its Task ID in `studies/atlas-job-queue.json` (machine-managed queue, NOT `HUMAN_QUEUE.md`), and immediately continue exploring other regions while periodically polling completed tasks.
6. **Human queue strictly for scientific review & external submission**: Use `HUMAN_QUEUE.md` exclusively for human scientific review and external catalogue submissions (e.g., AAVSO VSX dossiers). Never submit externally, create accounts, or wait for human response before advancing to the next patch.
7. **Handling prior-reported stars**: Remove prior-reported stars (including unperiodized ML classifications such as Arévalo+ 2026) from the **first-slot novelty priority queue**, while **preserving their scientific support state and research records** (never mislabel them as negative results or discard their dossiers).

## Success

- Multiple non-overlapping sky patches explored with `catflags == 0` and cumulative multiple-testing accounting.
- Early prior-literature screening separates genuinely unreported-in-searched-catalogues candidates from prior-reported objects before investing deep follow-up effort.
- Top novelty candidates are ranked transparently in `studies/EXPLORATION_LEDGER.md` and queued in `HUMAN_QUEUE.md` when human action is required.
- All records pass `uv run ultra candidates` and `uv run pytest -q`.

## Typical failures

- **Depth-first fixation on a prior-reported star**: Spending deep follow-up or a scarce first VSX slot on an object already flagged in an automated catalogue (e.g., Arévalo+ 2026) before checking wider sky for cleaner unreported candidates.
- **Treating insufficient checks as novelty**: Marking a candidate as unreported when live VSX, SIMBAD, or VizieR all-catalogue inventory timed out or was skipped.
- **Mislabeling prior-reported stars as negative results**: A previously classified variable star is still a real variable; preserve its scientific state separately from novelty priority.
- **Unbounded DuckDB / multiprocessing**: Always run under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`.

## Verification

- `uv run ultra candidates studies/<study>/candidates.json` exits 0 (`ok`).
- `uv run pytest -q` passes (including `tests/test_exploration_registry.py` and `tests/test_skills.py`).
- `studies/exploration-registry.json`, `studies/EXPLORATION_LEDGER.md`, and `HUMAN_QUEUE.md` accurately separate scientific support, prior literature, external registration, and queue status.

## Example

1. Retain `Gaia DR3 4408556953212027520` (`independently_supported`, prior ML classification in Arévalo+ 2026) as `on_hold` in `HUMAN_QUEUE.md` while searching for a higher-novelty first-slot candidate.
2. Scan unexplored local patches (`hats-n5-7831-p002`, `p003`, ...) in parallel -> apply cheap `g`/`r` + alias checks -> run early live VSX / SIMBAD / VizieR 5" inventory / Gaia DR3 -> rank strictly unreported candidates -> perform deep follow-up and queue ATLAS validation only for top novelty candidates.
