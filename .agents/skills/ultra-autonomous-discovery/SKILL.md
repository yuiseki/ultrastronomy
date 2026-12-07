---
name: ultra-autonomous-discovery
description: Continue ultrastronomy's exploratory discovery without blocking - search unexplored ZTF DR24 HATS sky patches with the frozen periods2 search, keep the exploration registry and its checkpoints, screen survivors cheaply and for novelty, rank them, queue independent validation, and prepare HUMAN_QUEUE.md items. Use when asked to explore or to continue exploring, when resuming after an interruption, or when keeping the registry, the ledger or the Human Action Queue.
license: Apache-2.0
compatibility: Requires Python 3.11+, uv, a local ZTF DR24 HATS store at $ULTRA_HATS_DIR, DuckDB, and network access to VSX, SIMBAD and VizieR for the novelty checks.
---

# ultra-autonomous-discovery

Breadth first, novelty first: many patches searched once with a frozen search, cheap checks before expensive ones, deep follow-up only for what ranks high on novelty. The shared rules are in `docs/research-workflow.md`; this skill says how to work through them and points to the section for each.

## When to use

- You were told to explore, or to continue exploring. Resume from the registry's checkpoints; do not start over with a rediscovery run and do not ask which mission to run.
- You are keeping `studies/exploration-registry.json`, `studies/EXPLORATION_LEDGER.md` or `HUMAN_QUEUE.md`.

VSX accepts one submission at a time from a first-time contributor, and that slot is in use (`docs/research-workflow.md`, "VSX submissions"). That is why the work is breadth first: candidates are ranked and prepared, not pushed one by one.

## Inputs

- The person's budget (time, compute, requests). There is no budget command for studies: you keep to it and stop when it is reached (`docs/research-workflow.md`, "Budgets, checkpoints, interruption").
- `studies/exploration-registry.json`: explored patches, `cumulative_n_searched`, and each patch's `checkpoint` (`last_completed_stage` and the ids involved).
- `studies/EXPLORATION_LEDGER.md`, `HUMAN_QUEUE.md`, `studies/atlas-job-queue.json`, `studies/LEDGER_ISSUES.md`, `docs/history.md`.
- The local HATS store at `$ULTRA_HATS_DIR` (`docs/research-workflow.md`, "Local HATS data"). Reuse partitions already on disk first.

## Tools and data

- `src/ultrastronomy/exploration_registry.py`: `ExplorationRegistry` (`check_overlap`, `cumulative_n_searched`, `add_or_update_patch`, `render_ledger_markdown`), `PatchRecord`, `alpha_spending_log10_fap_threshold` (and `bonferroni_log10_fap_threshold`, for reading old records).
- `src/ultrastronomy/hats_store.py` (cone and id queries), `src/ultrastronomy/periods2.py` (`best_periods`, `masked`), `src/ultrastronomy/mission_discovery.py` (`near_alias_2pct`).
- `src/ultrastronomy/atlas_queue.py` and the `ultra-atlas-photometry` skill for independent data.
- Every computation over real data runs with memory and CPU limits, for example under `systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400%`, with a bounded process pool.
- Related skills: `ultra-follow-up`, `ultra-periods`, `ultra-prior-work`, `ultra-explain`.

## The loop

1. Resume. Read the registry. For a patch whose checkpoint is not at its last stage, continue from `last_completed_stage`. Check pending ATLAS tasks once (`check_atlas_task`); do not wait for them.
2. Choose a patch that `check_overlap` accepts. Write its `plan.md` before the search: patch bounds, `catflags == 0`, at least 100 epochs, the magnitude range for this patch, `periods2`, and the threshold from the sequential rule for this patch's index k. Each patch's plan is the authority for its range; ranges have differed by patch.
3. Search with `periods2`. A star survives only under the sequential rule, `log10 FAP < -5 - log10(k(k+1)) - log10(max(n_k,1))` (`alpha_spending_log10_fap_threshold`; `docs/research-workflow.md`, "Many stars, one threshold"); the old per-patch and cumulative thresholds do not decide. Update the registry and its checkpoint.
4. Cheap local checks on survivors, no network: `near_alias_2pct` and `periods2.masked`, a brighter ZTF neighbour within 5", the g band with `catflags == 0`.
5. Novelty checks on what is left (`docs/research-workflow.md`, "Novelty checks and what they support"). `not_found_in_searched_catalogues` needs VSX, SIMBAD and a completed unrestricted VizieR all-catalogue cone search; a keyword sweep or selected tables is not that search. Otherwise record `insufficiently_checked`.
6. Rank for follow-up: no prior report in the completed checks, a clear signal in both ZTF bands, low alias and blending risk (isolated in Gaia DR3), suitable for independent data (brightness and declination for ATLAS), a plausible physical class. Write the ranking in the ledger with Gaia DR3 ids.
7. For the top of the ranking only: a validation study (`ultra-follow-up`) and, when every condition of "ATLAS forced photometry" holds, an ATLAS request through the queue. `insufficiently_checked` blocks both the request and any novelty claim.
8. Prepare `HUMAN_QUEUE.md` items for what only a person can do: scientific review, a VSX submission, recording an acceptance. Never wait on them.
9. Checkpoint: registry, ledger and finished studies (never `README.md`; `AGENTS.md`, "Where files go"). Under the maintainer's standing approval in their own environment, commit and push at each checkpoint (a finished patch, a finished validation, a ledger repair); a partial computation is not committed as if done. Any other participant decides themselves whether to commit or publish.
10. Next patch, until the budget is reached. Then stop and say where the next agent resumes.

Prior-reported stars leave the novelty ranking, not the records: they keep their scientific state and their studies.

A problem found in a ledger that a ledger edit alone cannot fix goes in `studies/LEDGER_ISSUES.md`. Past records are not rewritten.

## Success

- New patches do not overlap explored ones, each has a plan committed before its search, and survival was decided by the sequential rule.
- Each followed-up object has its four states recorded separately (`docs/research-workflow.md`, "Four separate states"), named by Gaia DR3 id.
- The registry's checkpoints say exactly where to resume; `uv run ultra candidates` reports `ok` for every touched `candidates.json`.
- No object is described as discovered, new or confirmed.

## Typical failures

- Starting over with rediscovery, or asking which mission to run, when told to explore.
- Deciding survival with the per-patch threshold.
- Recording `not_found_in_searched_catalogues` after the all-catalogue search timed out, or sending an ATLAS request for such a star.
- Treating a token, the repository or this skill as an approval.
- Spending deep follow-up on a prior-reported star while cleaner ones are unranked; or dropping such a star's records as if they were negative results.
- Informal labels ("#2") instead of Gaia DR3 ids; machine-specific absolute paths in new records.
- Unbounded DuckDB queries or process pools.
- Waiting on `HUMAN_QUEUE.md` or a pending ATLAS task.
- Recording `externally_confirmed`, a VSX status, or any submission: those are a person's acts.

## Verification

- `uv run ultra candidates studies/<study>/candidates.json` exits 0 for every study touched.
- `uv run pytest -q` passes.
- `git log` shows each patch's `plan.md` committed before its results.
- The registry, `EXPLORATION_LEDGER.md` and `HUMAN_QUEUE.md` agree, and keep scientific support, novelty, external registration and queue status apart.

## Example

Resume: the registry's last patch is checkpointed at its final stage, so choose the next non-overlapping patch, commit its plan with the sequential threshold for its index, search, run the cheap checks, then the novelty checks. One survivor's VizieR all-catalogue search times out: it is recorded `insufficiently_checked`, gets no ATLAS request, and is retried later. Another passes all checks and ranks first: commit its validation plan, queue the ATLAS request (this agent runs for the maintainer, whose standing approval covers it), commit the patch as a checkpoint, and go on to the next patch without waiting.
