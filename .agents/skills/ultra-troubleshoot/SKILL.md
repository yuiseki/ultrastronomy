---
name: ultra-troubleshoot
description: What to do when an ultrastronomy command refuses, fails, hangs or prints something unexpected - a refused lock, a failed or slow download, a used-up request budget, an evaluation that seems stuck, a record that will not export, a changed plan or changed code. Use when any `ultra` command exits non-zero or prints a message you do not understand, when a data service does not answer, or before retrying, deleting or editing anything to get past an error.
license: Apache-2.0
---

# ultra-troubleshoot

Most messages of the harness are refusals, not crashes. A refusal means the harness is doing its job: the way out is almost never to force it.

## When to use

A command printed an error, exited with a code other than 0, or has been silent for longer than you expected. Read this before the second attempt, not after the fifth.

## Inputs

- The exact message, and the exit code.
- `uv run ultra status runs/<name>`: what the harness thinks is done.
- `runs/<name>/log.jsonl`: every command that touched the run, failures included. Read the last lines.

## Tools and data

`ultra status`, `ultra gates` and the log are enough to diagnose every case below. You never need to open `.cache/`, and you never need to edit a file the program wrote (`plan.lock`, `provenance.json`, `results.json`, `measured.md`, `log.jsonl`).

## What is never the fix

- Deleting or editing `plan.lock`, or editing `plan.json` after the lock.
- Editing `results.json`, `measured.md`, `provenance.json` or `log.jsonl`.
- Changing anything under `src/` or `missions/` to make a refusal go away.
- Filling a missing value, a failed download or an empty group with a default.
- Lowering the sample or changing the seed after a table was seen.

If one of these looks like the only way forward, the run is over. Report it as stopped, say why, and offer a new run under a new name.

## Messages and what to do

Each row starts with words the program prints.

| Message contains | It means | Do |
|---|---|---|
| "plan is not ready to lock" | Fields of `plan.json` are empty or out of range. The list below the message names each one | Fill them in with the `ultra-plan` skill, then lock again |
| "requests but `data.max_requests` is" | The plan can need more requests than its own budget allows | Before the lock this is still editable: raise `data.max_requests` if the person agrees to the number, or sample less |
| "the plan uses announcement wording" | A sentence of the plan uses a word such as "discover" or "confirm" | Rewrite the sentence to say what will be measured. Do not look for a synonym |
| "plan is already locked. Start a new run to change it." | You ran `ultra lock` twice, or want to change a locked plan | Nothing, if the plan is right. Otherwise `ultra init` a new name and say in `seen_before_lock` what you saw |
| "plan is not locked. Run `ultra lock` before touching data." | A data step was tried before the lock | Lock first |
| "plan.json changed after it was locked. Start a new run instead." | The plan was edited after the lock, even by one space | Start a new run. Do not try to restore the old bytes by hand |
| "changed since the plan was locked" | A code module or a mission file differs from what the lock recorded, usually after `git pull` or an edit | Undo your edit, or check out the commit the message names. If neither is possible, start a new run |
| "nothing was fetched. Re-run with --confirm to go ahead." | Not an error. `ultra fetch` showed the request count and waited | Tell the person the number, then add `--confirm` |
| "fetch failed after" | A download failed, or the budget ran out. The type of error follows | See "A failed download" below |
| "is used up" | The run has made as many requests as `data.max_requests` allows, over all attempts | Stop. The plan is locked, so more requests means a new run. Report what was done |
| "IRSA did not return a table" | The light-curve service answered with an error page | Treat as a failed download |
| "are not in the cache" | `ultra evaluate` or `ultra gates` needs data that is not on this machine | For your own run, `ultra fetch` did not finish: run it again. For someone else's record, use the `ultra-verify-record` skill |
| "run `ultra fetch` and `ultra evaluate` first" | `ultra gates` was run on a run with no results yet | Follow `ultra status` |
| "not exported: gates failed" | `ultra export` runs the gates itself | Fix what `ultra gates` names: see [the gates, one by one](../ultra-report/references/gates.md) |
| "not exported: a synthetic run is a demo, not a contribution" | You tried to export the demo | Nothing. The demo is not shared |
| "already exists" | A run or a record of that name is there | Pick another name. Do not delete the old one |
| "The record was not checked." | `ultra verify --refetch` could not download. Exit code 2 | Not a verdict on the record. Run the same command again later |

## A failed download

1. Run the same command again: `uv run ultra fetch runs/<name> --confirm`. What was downloaded is cached and costs nothing.
2. If the same request fails again, wait a few minutes and try once more. Data services have bad hours.
3. After three failures, stop. Tell the person which service did not answer and that the run is incomplete. A run that stopped early and says why is a valid thing to report; it is not exported, because it has no results.

Every attempt's requests count against `data.max_requests`, and every failure stays in `log.jsonl` as `fetch_failed`. Mention the failed attempts under "Not verified" in the report.

Do not fetch the data by another route (a browser, `curl`, another API) and place it in the cache. The gates would recompute from data nobody else can get the same way.

## A command that seems stuck

| Command | Normal | Worry when |
|---|---|---|
| `ultra demo` | Under a minute | Several minutes |
| `ultra fetch` | The count it printed, times 4 to 12 seconds per request | One request takes more than 3 to 5 minutes: it then fails by itself |
| `ultra evaluate`, `ultra gates`, `ultra export` on `ztf-known-periods` | One to five minutes each, with nothing printed meanwhile. Each recomputes every periodogram | More than 15 minutes |
| `ultra evaluate` on `ztf-nuclear-transients` | Seconds | A minute |

Do not interrupt a command inside its normal time, and do not start a second copy next to it. If your own time limit for one command is shorter than the normal time, raise it or run the command in the background and wait.

## Fewer objects than asked

`ultra fetch` prints the count per group. A group below what the plan asked for is a fact about the sample: a week without observations, a class label no longer in use, a patch of sky with few catalogued stars. It is reported, not retried. If a side of the comparison ends below 10 objects the verdict will be `undecided`, and that is the correct result of this run.

## The tool itself is missing or broken

- `uv` is not installed: tell the person. Do not install system packages yourself.
- `uv run ultra demo` fails: stop. A broken pipeline must not touch real data. Report the full error.
- `uv run pytest` fails on a fresh checkout: that is a bug in the harness. Report it as in `CONTRIBUTING.md`, section 2.

## Success

The command that failed now exits 0 without any file of the program having been edited by hand, or the run is reported as stopped with the reason. Both are acceptable ends. A run pushed through by a workaround is not.

## Typical failures

- Retrying the same failing command ten times. Three is the limit.
- Reading a refusal as a bug and patching the code. The lock then no longer matches and every later command refuses.
- Deleting the run directory to "start clean" under the same name. The earlier attempt disappears from the record. Use a new name and mention the earlier attempt.
- Treating exit code 2 of `ultra verify` as a failed record.
- Hiding the trouble. The report has a place for it: "Not verified", and `### Harness and skills` for problems of the harness itself.

## Verification

`uv run ultra status runs/<name>` shows the step as done, and `git status` shows no change under `src/` or `missions/`. The last lines of `log.jsonl` still hold the failures.

## Example

`ultra fetch` stops with "fetch failed after 31 requests: TimeoutError: timed out". Run it again: it resumes from the cache and fails at the same request. Wait five minutes, run it a third time: it completes. `ultra evaluate` then works. In the report, under "Not verified": "Two fetch attempts failed with a timeout of the light-curve service before the third completed. The log has them."
