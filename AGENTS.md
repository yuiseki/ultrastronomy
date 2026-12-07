# ultrastronomy: instructions for agents

ultrastronomy is research on public sky data, done by people with their AI agents, checkable by anyone. It has two tracks that run in parallel:

- Rediscovery: re-find objects astronomers already know, with a locked plan, to measure how well a search works. The program recomputes every number.
- Exploratory discovery: search unexplored sky for periodic variable stars that no catalogue lists, validate what is flagged with independent data, and prepare what a person needs to submit it.

`docs/research-workflow.md` is the reference for how both are done: the four separate states of an object, the novelty checks, the multiple-testing threshold, ATLAS, the Human Action Queue, approvals, budgets and checkpoints. Read it before exploratory work. `docs/history.md` says what has happened so far. `docs/gaia-dr4.md` says how Gaia DR4 is kept locally and what to watch for in its time series.

## Where to start

| You were asked to | Start with |
|---|---|
| Take part, with no further instruction | A rediscovery run: `.agents/skills/ultra-rediscovery-run/SKILL.md`. If the person has no preference, mission `ztf-known-periods-v2` |
| Explore, or continue exploring | `.agents/skills/ultra-autonomous-discovery/SKILL.md`. Resume from the registry's checkpoints. Do not start over with rediscovery and do not ask which mission to run |
| Validate one object | `.agents/skills/ultra-follow-up/SKILL.md` |
| Check someone else's record or study | `.agents/skills/ultra-verify-record/SKILL.md` |

Missions run through the harness:

| Mission | Looks at | Read first |
|---|---|---|
| `ztf-known-periods-v2` | Catalogued variable stars in ZTF light curves, with the search masking daily and lunar frequencies. About 50 requests, 10 minutes | `missions/ztf-known-periods-v2/README.md` |
| `ztf-known-periods` | The same, with the first version of the search. Kept so its records stay comparable | `missions/ztf-known-periods/README.md` |
| `ztf-nuclear-transients` | Flares at the centres of galaxies, in ZTF alerts. About 110 requests, 8 minutes | `missions/ztf-nuclear-transients/README.md` |
| `ztf-uncatalogued-periods` | Discovery through the harness: flags uncatalogued periodic stars in fetched patches | `missions/ztf-uncatalogued-periods/README.md` |

## Where files go

The checkout of this repository is your working directory, always. Do not work in, write to, or read data from anywhere outside it.

- Every file that git does not track goes under `tmp/` at the top of the checkout. git ignores it.
- `tmp/data/`: downloaded survey and catalogue data, one directory per source: `tmp/data/hats/ztf_dr24`, `tmp/data/atlas`, `tmp/data/tesscut`, `tmp/data/panstarrs`, `tmp/data/vizier`, `tmp/data/gaia-dr4` (the official Gaia DR4 layout, `docs/gaia-dr4.md`), and so on. This is the default of `ULTRA_DATA_DIR` (`src/ultrastronomy/data_paths.py`).
- `studies/<study>/` is the one place of a study: its plan, scripts, evidence and report, drafts included. There is no second tree of study directories.
- `tmp/cache/<study>/`: the files of a study that are not committed: caches and checkpoints (`external-cache.json`, `checkpoint.json`) and run logs. Scripts get these paths from `data_paths.study_untracked_file`; a cache committed with an older record stays in that record.
- `tmp/hats-discovery/`: logs, exit codes and workflow state of `tools/hats_discovery.py`. Never write into `.git/`.
- `tmp/gaia-dr4-store/`: logs of `tools/gaia_dr4_store.py`.
- `README.md` introduces the project to people; it is not a research ledger. Do not add a study's results, patch counts, candidates or progress to it: they belong in the study, the registry, `docs/history.md` (milestones) and `HUMAN_QUEUE.md`. Change `README.md` only when the project reaches a major milestone, and then replace what it says rather than append.
- Anything else that is not tracked: scratch files, logs, intermediate outputs, raw responses that are not to be committed. Put each under its own subdirectory of `tmp/`, never directly in it.
- Not in your home directory, not in a shared temporary directory such as `/tmp`, not in another repository.
- Code finds data through `ultrastronomy.data_paths` (`data_dir()`, `hats_dir()`, `atlas_dir()`), never through an absolute path. A person who keeps data elsewhere sets `ULTRA_DATA_DIR`; you do not choose another place yourself.

## Rules for every agent

1. Numbers come from programs, never from memory or estimate.
2. A plan is committed before the data it is about is read: a rediscovery plan before the fetch, a validation plan before the independent data. A plan is not changed afterwards; a different plan is a different run or study. Work designed after its data was seen is marked exploratory.
3. `supported`, `rejected`, `undecided`, and a `rejected` candidate are results. Do not rescue one by changing the threshold, the sample or the objects.
4. A failure is reported as a failure. Retrying after a network error is allowed; filling a gap with a default is not.
5. Keep to the person's budget. If none was given for a rediscovery run, ask. You cannot see how much AI usage remains; never state or estimate it.
6. Say what you do not know. Not found is not the same as not there: say what was searched. An AI's conclusion, yours included, is not a check.
7. Never announce a find. Use the states in `docs/research-workflow.md`. Never submit to VSX or any catalogue, never create an account, never record `externally_confirmed`: those are a person's acts.
8. Never read, print, log or commit a token or `.env` file. Send nothing about the person to any service.

## Approvals

The person running you gives approvals, in their own instructions. This file grants none, and a token or git credentials in your environment are not an approval.

The maintainer has given their own agents, in their own environment, a standing approval for ATLAS forced-photometry requests (under the conditions in `docs/research-workflow.md`) and for checkpoint commits and pushes of research records. If you are running for the maintainer and they have told you so, act within that scope without asking again. It does not apply to any other participant: for them, committing and opening a pull request publishes under their name, so stop at `ultra export` (or a finished study) and ask.

## Skills

Open the `SKILL.md` before acting.

| Situation | Skill |
|---|---|
| A rediscovery run, start to export | `.agents/skills/ultra-rediscovery-run/SKILL.md` |
| Filling in `plan.json`, or `ultra lock` refused | `.agents/skills/ultra-plan/SKILL.md` |
| Writing a rediscovery `claims.json` and `report.md`, or `ultra gates` failed | `.agents/skills/ultra-report/SKILL.md` |
| Explaining a number of `ztf-nuclear-transients` | `.agents/skills/ultra-alert-photometry/SKILL.md` |
| Choosing a level, or explaining a number, of any period search | `.agents/skills/ultra-periods/SKILL.md` |
| Exploring sky patches, keeping the registry, preparing `HUMAN_QUEUE.md` items | `.agents/skills/ultra-autonomous-discovery/SKILL.md` |
| Following up a flagged object: novelty, independent data, `candidates.json` | `.agents/skills/ultra-follow-up/SKILL.md` |
| Requesting and analysing ATLAS forced photometry | `.agents/skills/ultra-atlas-photometry/SKILL.md` |
| Reading a paper or report of a find, or about to repeat a claim you did not compute | `.agents/skills/ultra-prior-work/SKILL.md` |
| Telling the person what is happening or what was found out | `.agents/skills/ultra-explain/SKILL.md` |
| Asked where things stand, or how runs compare | `.agents/skills/ultra-read-results/SKILL.md` |
| Checking someone else's record, study or pull request | `.agents/skills/ultra-verify-record/SKILL.md` |
| A command refused, failed, or has been silent for long | `.agents/skills/ultra-troubleshoot/SKILL.md` |
| A new mission, or a change to `missions/` or the compute code | `.agents/skills/ultra-new-mission/SKILL.md` |

## Commands

```sh
uv run ultra demo                         # the rediscovery pipeline on synthetic data, offline
uv run ultra status runs/<name>           # what is done in a run, what comes next
uv run ultra candidates <candidates.json> # structure of a candidate file
uv run pytest                             # the harness's own tests
```

## When the harness or a skill is wrong

Say so in the report (a `### Harness and skills` sub-heading under "Not verified" in a rediscovery report, a section in a study report) and tell the person. A problem in the ledgers goes in `studies/LEDGER_ISSUES.md`.
