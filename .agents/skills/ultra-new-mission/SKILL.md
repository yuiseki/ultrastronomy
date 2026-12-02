---
name: ultra-new-mission
description: Propose and build a new ultrastronomy mission, or a new version of an existing one - choose a question with known answers, check that it is not already done, fix the search and the cutoffs before data, and add it without invalidating the records that exist. Use when someone wants ultrastronomy to look at a different kind of object, another survey or another method, wants to improve a mission's search, or before changing any file under missions/ or any module that computes results.
license: Apache-2.0
compatibility: Requires Python 3.11+, uv and git. Building a mission is development work on the harness, not a run.
---

# ultra-new-mission

A mission is a question with known answers, a fixed search, and a way for a stranger to recompute everything. Most ideas for a mission fail the first of these, and it is cheap to find that out before any code.

## When to use

- A person proposes a new target: other objects, another survey, another method.
- A person wants to improve the search of an existing mission.
- You are about to edit `missions/` or a module listed in `COMPUTE` in `src/ultrastronomy/run.py`.

Not during a run. A run uses a mission as it is.

## Inputs

- The idea, in one sentence that names the objects and the data.
- `CONTRIBUTING.md`, section 3: the four things a mission needs before any code.
- `docs/related-work.md`: what was looked at and set aside, with reasons. Read it before searching again.
- The existing missions, as worked examples: `missions/ztf-nuclear-transients/` (kind `screen`), `missions/ztf-known-periods/` (kind `periods`), its version 2, and the Discovery mission `missions/ztf-uncatalogued-periods/`.

## Tools and data

- `src/ultrastronomy/pipelines.py`: the interface a mission kind implements.
- `src/ultrastronomy/mission.py`, `decide`: the decision rule, shared by every mission.
- `tests/test_mission_periods.py`: how a mission is tested against a fake network.
- [references/checklist.md](references/checklist.md): the design questions and the build steps in full.
- [references/staging.md](references/staging.md): the stages of `docs/discovery.md` (Rediscovery, Discovery, Validation, Confirmation) in practice, what each must show before the next begins, and what changes when the objects move.

## The four prerequisites

Open an issue with these before writing code. If one cannot be met, the mission cannot be built, and saying so is the result.

| Need | Why | Fails when |
|---|---|---|
| A list of known objects with a licence that allows copying it, or a public catalogue that can be queried per run | The search is measured on answers nobody here produced | The list is a paper's table without a licence, or the "known" objects are the output of the very search under test |
| A public data source whose terms allow this use, with no account | Anyone must be able to download the same data again | It needs a login or a key, forbids automated access, or serves different rows each time with no way to cut at a fixed date |
| A search taken from published criteria or a textbook method | The mission tests a method, it does not invent one | The search is tuned on the known objects it will be scored on |
| A statement of how the known objects were selected | That selection is the main other explanation for a good result | Nobody can say |

## Which stage is this?

A proposal says which of the four stages of `docs/discovery.md` it serves: Rediscovery, Discovery, Validation or Confirmation. The `ztf-known-periods*` and `ztf-nuclear-transients` missions are Rediscovery; `ztf-uncatalogued-periods` is a Discovery mission, to be run as confirmatory only once its method's Rediscovery numbers meet the criteria written down beforehand in `docs/discovery.md`. Exploration of HATS patches and validation of flagged objects happen in `studies/`, outside the harness (`docs/research-workflow.md`). [references/staging.md](references/staging.md) has the stages.

A reported find elsewhere is not a reason to skip stages. It is a reason to read how that find was confirmed.

## Before the issue: is it already done, or already built?

Read the `ultra-prior-work` skill. Search for existing work on exactly this question: the survey's own papers, the broker's or archive's documentation, citizen-science projects, and the catalogue's own statistics. Search separately for tools that already do the steps you would build. Three outcomes:

- Someone has measured it, on more data and with more care. Then there is no mission; note the reference in `docs/related-work.md` and stop.
- Someone has measured something close. Say what differs and whether the difference matters.
- Nothing found. Say what you searched for. "Nothing found" is not "nothing exists".

## The design questions

Answer each in the issue. The checklist has the reasoning and what the existing missions answered.

1. What exactly counts as "found", decided before any data?
2. Where do the known objects come from, and is that source independent of the data being searched?
3. What is the background, and why would the search flag it less?
4. Which columns or catalogue fields would hand the search its answer, and how are they kept out?
5. What fixed cutoffs make a later download select the same objects and the same rows?
6. What does the injection test add, and what is unrealistic about it?
7. How many requests does a small run need, and how long does it compute?
8. Where could a person take a flagged object, if anywhere?
9. Which observations are set aside before the method runs, so that recovering them is a test and not a lookup?
10. How many possibilities does the search try, what are the negatives, and how often would chance alone give a match?

## Building it

Tests first, every step. In short:

1. `missions/<id>/mission.json`, `README.md`, and the list of known objects or the rule that queries it.
2. If no existing kind fits: a pipeline class with the methods of `Screen` in `pipelines.py`, and an entry for the new kind in `COMPUTE`.
3. Tests with a fake network: known objects are found, the sample is repeatable from the seed, and each kind of tampering is caught by a gate.
4. A reading skill for the mission, and rows in `AGENTS.md`.
5. The first real run, with everything you saw while building declared in `seen_before_lock`.

## What must not happen to existing records

A record can be recomputed only with the compute code it was locked under. The lock covers the modules listed for its mission kind in `COMPUTE`, and the mission's files.

- Do not edit a module that an existing kind lists in `COMPUTE`, or a file of an existing mission, to make room for a new one. Put new computation in new modules.
- After your change, every record in `contributions/` must still pass `code_unchanged`. Check with the command under "Verification".
- Tightening a gate is different: gates, the command line and `run.py` are outside the lock on purpose, so a stricter check does not invalidate what it checks.

## A new version of a search

Improving a search after seeing which objects it missed is tuning, and the old records then say nothing about the new version.

- Decide the change on objects no recorded run has used: other seeds, kept aside for this.
- Ship it as a new mission id or a new kind, next to the old one. The old records stay valid for the old search.
- State in the new mission's README what was seen before the change.
- The first runs of the new version are its first test, with a locked plan like any other.

## Success

An issue that answers the four prerequisites and the ten questions, or that says which one cannot be met. If built: a stranger's agent can complete a run of the new mission from `AGENTS.md` alone, `uv run pytest` passes, and every earlier record still verifies.

## Typical failures

- Starting with the code. The second mission's first record had to be made four times because rounding and speed were fixed after its results had been seen; each attempt is declared in its plan, and it would have been avoided by fixing those on a fake network first.
- Known objects selected by the same kind of data as the search uses. The recall then mostly shows that two programs agree. If part of the list is like that, keep it as a separate group and out of the verdict.
- Storing floats at full precision. Two machines differ in the last digit and the record fails to recompute. Round what is stored.
- Network settings such as a timeout inside a compute module: changing one then invalidates every record of that kind.
- A catalogue queried without a cutoff. It grows, and last month's sample cannot be drawn again.
- Calling the background's flag rate a false-alarm rate when the catalogue of known objects is incomplete.
- A mission whose only possible "win" is an announcement.
- Success defined as "the known object was found". Define it as numbers fixed beforehand: a tolerance, a share recovered, a share of negatives matched.
- Using the full published answer as input and calling the result a recovery.
- Your own formulas for time scales, reference frames or orbits, where a tested library exists.
- Building a large search because a reported find used one.

## Verification

```sh
uv run pytest
for r in contributions/*/; do uv run ultra verify "$r" | grep code_unchanged; done
uv run ultra demo
```

Every line of the second command must start with PASS. Then give `AGENTS.md` and the new mission to an agent that has not seen it, as in `evals/README.md`, and read where it got lost.

## Example

The issue that became `ztf-known-periods`, in brief. Known objects: VSX, queried per run, entries above a fixed number ignored. Data: IRSA's ZTF light curves, cut at a fixed date, no account. Search: a Lomb-Scargle periodogram, a textbook method, with frequencies at whole cycles per day left out. Selection: VSX holds what surveys and observers submitted; part of it comes from ZTF itself, so those entries are a separate group and the verdict uses only the ones found elsewhere. Found: flagged, and within 1% of the catalogued period or its half or double, fixed before the first download. Follow-up: VSX accepts submissions, so a flagged star has somewhere to go, outside the run.
