---
name: ultra-verify-record
description: Check an ultrastronomy record or study that someone else made - download a record's data again and recompute it with your own copy of the code, review a study against its plan and evidence, and read the parts no program can check. Use when asked to review a pull request that adds a record under contributions/ or a study under studies/, to verify or replicate somebody's run, to decide whether a record can be trusted, or when `ultra verify` fails or exits with code 2.
license: Apache-2.0
compatibility: Requires Python 3.11+, uv, git, and network access to the mission's data services.
---

# ultra-verify-record

A record is a claim that anyone can recompute. Checking one is as much a contribution as making one, and it costs no plan and no seed.

The program does half of the check. The other half is reading, and it is yours.

## When to use

A record exists in `contributions/<name>/`, or a study in `studies/<name>/`, on a branch, in a pull request or in a folder someone sent, and a person wants to know whether it holds. For a study, go to "Reviewing a study".

## Inputs

- The record: `plan.json`, `plan.lock`, `log.jsonl`, `provenance.json`, `results.json`, `measured.md`, `claims.json`, `report.md`.
- For a study: `plan.md`, `candidates.json`, `evidence/`, `reproduce.py`, `report.md`, and the commits that added them.
- A checkout of the main branch that you trust. The checking code must come from there, never from the branch under review.
- The person's go-ahead for the downloads: `ultra verify` prints the count first.

## Tools and data

- `uv run ultra verify contributions/<name> --refetch --confirm`: downloads what the record's plan selects into `.cache/verify/<name>`, then runs every gate against that copy.
- `git diff --name-only main...<branch>`: what the branch touches.
- [The gates, one by one](../ultra-report/references/gates.md): what each line of the output means.
- `docs/design.md`, "What is not enforced": the known holes.

## Steps

1. See what the branch changes, without running any of it.

   ```sh
   git fetch origin
   git diff --name-only main...origin/<branch>
   ```

   A record's pull request adds files under one new `contributions/<name>/` and regenerates `RESULTS.md`. Anything under `src/`, `missions/`, `tests/` or `.github/` is a code change and gets a code review, separately. A changed file in a record that is already merged is refused outright.

2. Stay on main and take only the record.

   ```sh
   git switch main
   git restore --source=origin/<branch> -- contributions/<name>
   ```

   The gates are only as honest as the code that runs them. Checking out the whole branch would let it bring its own gates.

3. Show the request count, tell the person, then download and recompute.

   ```sh
   uv run ultra verify contributions/<name> --refetch
   uv run ultra verify contributions/<name> --refetch --confirm
   ```

4. Read the exit code.

   | Exit | Meaning | Do |
   |---|---|---|
   | 0 | Every gate passed on data you downloaded yourself | Go on to step 5 |
   | 1 | A gate failed | Report which, with its message. See below for the three common ones |
   | 2 | A download failed. The record was not checked | Run the same command again later. Say "not checked", never "failed" |

5. Read what no gate reads: the list below.
6. Tell the person what you checked and what you found, in three parts: recomputed, read, not checked. Merging is theirs.
7. Put the working tree back: `git restore --staged --worktree contributions/<name>` if the record is not to stay.

## Three failures that are not fraud

- `code_unchanged`: the record was locked with another version of the compute code. The message names the commit. A record can only be recomputed with the code it was locked under, so it cannot be merged against the current main as it is. Say so; do not edit the lock.
- `data_matches_provenance` after a completed download: the archive now serves different rows for an object than the record's author received. Alerts and light curves are cut at a fixed date to prevent this, but archives do get reprocessed. Report the object and the two hashes.
- `sample_matches_plan`: the plan's seed no longer selects the same objects, usually because a catalogue entry was corrected or removed. Report the difference the message gives.

In all three the honest report is "this record can no longer be reproduced, for this reason".

## What you have to read yourself

The gates recompute numbers and compare text. These are outside their reach.

- Numbers in the author's own words. Every number under `## Inferred` and `## Not verified`, and in `claims.json`, must be in `measured.md` or `results.json`. Check each.
- An object described by parts. The gates keep identifiers out of the inferences, but an identifier can be split across sentences or described ("the brightest of the flagged stars"). Does any inference say what a particular object is?
- `seen_before_lock`. Does it mention the mission README and earlier results the author must have read? Is the threshold the same as an earlier run's without saying so?
- The seed. Compare with `contributions/*/plan.json`. A reused seed samples the same objects and adds nothing to the pool.
- The order of events. `plan.lock` and the log are files the author controls. Only a commit of the plan and lock that was pushed before the download shows that the plan came first: look at the branch's history. If there is none, the order rests on the author's word; say that.
- Thin "Not verified". Are flagged background objects listed? Are smaller-than-asked groups and failed attempts mentioned?
- Sentences that pass the wording check and still announce: hedged excitement, "worth a closer look", a guess placed among the caveats.
- Anything personal. A record is published as it is: no names beyond what the author chose to write, no tokens, no machine paths, and an `ai_budget` that says only what they meant to share.
- `RESULTS.md`. It is generated: `uv run ultra results` must print exactly the file.

## Reviewing a study

A study has no gates: nothing recomputes it for you, and `ultra candidates` checks only structure (`docs/research-workflow.md`, "What a check shows").

1. Plan before data. `git log --follow studies/<name>/plan.md` and the evidence's retrieval times: was the plan committed before the independent data was read? If not, the study is exploratory, whatever it says.
2. Rerun `reproduce.py` if the data is available to you (HATS at `$ULTRA_HATS_DIR`, ATLAS files in the ATLAS data directory), under memory and CPU limits, and compare its output with the evidence. Data you cannot get means "not rerun", not "failed".
3. `uv run ultra candidates studies/<name>/candidates.json` reports `ok`, and each step's evidence says what the step claims.
4. Novelty: `not_found_in_searched_catalogues` only with VSX, SIMBAD and a completed unrestricted VizieR all-catalogue cone search in the evidence; otherwise it should read `insufficiently_checked`.
5. Independence: data called independent comes from another survey and played no part in flagging. The other ZTF band alone is not.
6. Survival under the rule in force for that patch (`docs/research-workflow.md`, "Many stars, one threshold"): the sequential rule from p014 on; for earlier patches, see `studies/2026-12-02-threshold-reevaluation/`.
7. Objects named by Gaia DR3 id, no informal labels, no machine-specific paths, no `externally_confirmed` recorded by an agent, no wording that announces a find.

Problems in past ledgers go in `studies/LEDGER_ISSUES.md`; the study itself is not edited by you.

## Success

You can state, separately: the numbers were recomputed from data you downloaded yourself (or which gate stopped that); what you read and what you found there; what remains unchecked, at the least the order of events and whether any object is what its label says.

## Typical failures

- Checking out the pull request's branch and running its own `ultra`.
- Running the gates without `--refetch` on a record whose data you do not have, seeing `data_matches_provenance` fail, and calling the record bad.
- Stopping at exit 0. Three reviews of this harness passed misleading records through the gates each time; the reading is not optional.
- "Verified" as the whole report. Say what was verified.
- Repairing the record: fixing a typo in `report.md`, regenerating `results.json`. A record is the author's. Describe the problem and let them make a new one.

## Verification

`git status` shows nothing changed outside `contributions/<name>/` and `.cache/`. Your report names the commit of main you checked with.

## Example

"Checked `contributions/2026-11-30-bob` with main at 4983830. The branch adds only that folder and `RESULTS.md`. `ultra verify --refetch` made 47 requests and every gate passed: the numbers recompute from data I downloaded. Reading: the two numbers in the inferences match `measured.md`; the seed 55102 is not used by another record; the plan and lock were not pushed before the download, so the order of plan and data rests on the author's word. One sentence under Inferred calls the flagged stars 'worth a look', which says more than the run measured; I suggest moving it out. Not checked: whether any star is what the catalogue says."
