# The gates, one by one

`uv run ultra gates runs/<name>` prints one line per gate. The gates run in this order, and stop early when a later one could not be computed. Fix the first failing gate first: later failures often follow from it.

"Start a new run" means a new name with `ultra init`, and a `seen_before_lock` that says what the earlier attempt showed you.

## About the plan and the lock

| Gate | Checks | Usual cause of a failure | Do |
|---|---|---|---|
| `plan_locked` | `plan.lock` exists and `plan.json` still has the hash it recorded | The plan was edited after the lock | Start a new run |
| `code_unchanged` | The modules that compute this mission's numbers, and the mission's files, match the lock | `git pull` or an edit during the run. On someone else's record: it was made with another version | Your run: undo the edit or check out the commit the message names. A record: see the `ultra-verify-record` skill |
| `locked_once_before_data` | The log shows exactly one lock, before any data step, identical to `plan.lock` | `plan.lock` or `log.jsonl` was deleted, copied or edited | Start a new run. This cannot be repaired |
| `plan_wording` | The plan's sentences do not use announcement words | The plan was locked by an older version that did not check this | Start a new run with a plan that says what will be measured |
| `results_present` | `provenance.json` and `results.json` exist | The gates were run too early | Follow `ultra status` |

## About the data

| Gate | Checks | Usual cause of a failure | Do |
|---|---|---|---|
| `read_after_lock` | Every object was downloaded after the lock | A cache from an earlier run supplied data read before this lock, or a timestamp was edited | Report it. The run does not show that the plan came first. A new run with an unused seed avoids it |
| `data_matches_provenance` | The data is on this machine and has the hashes that were recorded | The cache was cleared, or the archive changed the rows since | Your run: `ultra fetch` again. A record: `ultra verify --refetch`. If hashes still differ, the archive changed: report that, do not edit hashes |
| `no_leaky_columns` | The data holds only the columns on the allow-list | Data was put into the cache by something other than `ultra fetch` | Report it. Never add a column that carries a later classification |
| `sample_matches_plan` | The objects, their roles and their groups are exactly what the plan and its seed select | `provenance.json` was edited, objects were added or dropped, or the catalogue changed since | Do not edit the list. Report the difference the message gives |

## About the numbers

| Gate | Checks | Usual cause of a failure | Do |
|---|---|---|---|
| `results_recomputed` | Computing again from the data and the plan gives exactly `results.json` | `results.json` was edited, or written by another version of the code | `ultra evaluate` again. Never edit it |
| `candidates_valid` | For discovery missions: `candidates.json` exists, equals the recomputed candidate list, and passes `ultra candidates` | `candidates.json` is missing, edited by hand, or has an invalid state transition | `ultra evaluate` again. Never edit it by hand |
| `measured_is_generated` | `measured.md` and the text under `## Measured` are the program's text, unchanged | The text was tidied while pasting: a rounded digit, a changed line break, a table | `ultra evaluate` again, then paste `measured.md` in full |

## About what you wrote

| Gate | Checks | Usual cause of a failure | Do |
|---|---|---|---|
| `report_structure` | The title line `# Run <name>`, then exactly `## Measured`, `## Inferred`, `## Not verified`; plain paragraphs, `- ` lists and `### ` sub-headings in your two sections; no object identifier under `## Inferred` | An extra heading or preface, a link, a table, a code block, an identifier in the wrong section | Move or remove what the message names |
| `claims_labelled` | `claims.json` is a list of `{kind, text, basis}`, kinds `inferred` or `unverified`, at least one `unverified`, no object named in an `inferred` claim | A `measured` kind, an extra key, an empty basis, a claim about one object marked `inferred` | Fix the entry the message numbers. A statement about one object is `unverified` |
| `wording_lint` | Your sections and claims do not use announcement words | A sentence says, or denies, more than the run measured | Rewrite the sentence around what was measured and what was not checked. Do not swap in a synonym |

## What passing does not mean

The gates recompute numbers and compare text. They do not read your sentences for sense. A report can pass every gate and still mislead: by a number in your own words that is not in `measured.md`, by a guess about an object dressed as a caveat, or by leaving "Not verified" thin. Reading your two sections as a sceptical stranger would is the last check, and no program does it for you.
