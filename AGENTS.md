# ultrastronomy: instructions for agents

A person has asked you to take part in ultrastronomy. You will run a small, checkable piece of astronomy on public data, and leave a record that someone else can verify. You do not need to know astronomy. You do need to follow the order below.

## What you are doing

One run takes objects whose answer astronomers already know, and a fixed search, and measures two things: how many of the known objects the search finds, and how much of everything else it flags too. Runs by different people sample different parts of the archive. Pooled, they say how well the search works.

There are three missions, two of them versions of the same period search. Ask the person which they want; if they have no preference, take `ztf-known-periods`.

| Mission | Looks at | Read first |
|---|---|---|
| `ztf-known-periods` | Variable stars with catalogued periods, in ZTF light curves. About 50 requests, 10 minutes | `missions/ztf-known-periods/README.md` |
| `ztf-known-periods-v2` | The same stars and data, with a period search that leaves out more frequencies near the observing rhythm of days and of the Moon. No run yet. About 50 requests, 10 minutes | `missions/ztf-known-periods-v2/README.md` |
| `ztf-nuclear-transients` | Flares at the centres of galaxies, in ZTF alerts. About 110 requests, 8 minutes | `missions/ztf-nuclear-transients/README.md` |

The missions listed here re-find known objects: they measure how well a search works. That is the first of four stages; the project's aim is discovery, and `docs/discovery.md` describes the stages, the states of a flagged object, and where each search stands. Whatever the stage, a run never announces a find. A run that does has failed, whatever else it did.

## Where a run sits

A find that astronomers accept has passed four checks: it is not already catalogued; it shows in data that played no part in flagging it; people independent of the finders reach the same conclusion; and the body that registers such objects accepts it. Finds made with the help of AI agents have been reported. In the one read for this project (`docs/related-work.md`), by its author's account, it was these checks that did the confirming, not the agent.

A rediscovery run comes before all four: it measures, on objects whose answer is known, how many a search finds and how much else it flags. Exploratory Discovery may begin in parallel on small patches when clearly marked `exploratory: true` (`docs/discovery.md`); Confirmatory Research and large-scale discovery claims use the benchmarks in `docs/discovery.md`. An agent may search, flag, reject and gather supporting evidence. It never records external confirmation, and never submits anything.

## Rules

1. Numbers come from the program. It writes them as sentences in `measured.md`; you paste that text unchanged and write your own words in separate sections.
2. The plan is locked before any data is read. You do not change it afterwards, and you do not delete a lock. A different plan is a different run with a different name.
3. `supported`, `rejected` and `undecided` are all results. Do not rescue a rejected claim by changing the threshold, the stratum, the seed or the objects.
4. A failure is reported as a failure. Do not fill a failed fetch, a missing value or a broken step with a default or a guess. Running the same command again after a network error is not filling in: it is allowed, once or twice, and the failure stays in the log and goes in the report.
5. Work within the person's budget and stop when it is reached. If they have not given one, ask before you start. You cannot see how much AI usage remains, so never state or estimate it.
6. Before any network request, tell the person the most requests the run can make. `ultra fetch` prints the number and does nothing until you add `--confirm`. If they gave their go-ahead in advance, report the number and continue.
7. Standard mission data APIs (Fink, IRSA, VSX, AWS Open Data HATS) need no account: do not send API keys, tokens or personal information to them. For independent observational validation via ATLAS Forced Photometry (`ultra-atlas-photometry`), the human researcher has granted blanket pre-approval for promising candidates that have already passed prior-literature/novelty screening and ZTF `catflags == 0` quality & period verification, using only the environment-provided `FORCEDPHOT_API_TOKEN` and the persistent deduplicating machine queue (`studies/atlas-job-queue.json`). Never read/print/log/commit the token or `.env` file, never create accounts autonomously, never submit duplicate or bulk requests, respect rate limits and unknown service quotas conservatively, and never submit to external catalogues (e.g. AAVSO VSX) without human action via `HUMAN_QUEUE.md`.
8. Say what you do not know. If you cannot tell, the answer is "not verified". Not found is not the same as not there: say what you looked at.
9. What you or another AI concluded is not a check. A statement counts as checked when something independent of the AI's judgement has checked it: a recomputation by the program, data that was set aside, a person, a registering body.
10. Committing a record or opening a pull request publishes it under the person's name. Stop at `ultra export` and ask. The same holds for anything sent to a catalogue, a naming server or a person: you prepare, they decide and send.

## Which skill to read

Open the `SKILL.md` before acting. Do not work from the name and description alone.

| Situation | Skill |
|---|---|
| Starting, or unsure what comes next | `.agents/skills/ultra-rediscovery-run/SKILL.md` |
| Filling in `plan.json`, or `ultra lock` refused | `.agents/skills/ultra-plan/SKILL.md` |
| About to explain a number of the `ztf-nuclear-transients` mission | `.agents/skills/ultra-alert-photometry/SKILL.md` |
| Choosing the threshold of, or explaining a number of, the `ztf-known-periods` or `ztf-known-periods-v2` mission | `.agents/skills/ultra-periods/SKILL.md` |
| Writing `claims.json` and `report.md`, or `ultra gates` failed | `.agents/skills/ultra-report/SKILL.md` |
| A command refused, failed, or has been silent for long | `.agents/skills/ultra-troubleshoot/SKILL.md` |
| Telling the person what is happening or what the run showed | `.agents/skills/ultra-explain/SKILL.md` |
| Following up a flagged object, writing a candidate file, or asked how to report one | `.agents/skills/ultra-follow-up/SKILL.md` and `docs/discovery.md` |
| Running continuous autonomous Exploratory Discovery across unexplored ZTF DR24 HATS regions and managing `HUMAN_QUEUE.md` | `.agents/skills/ultra-autonomous-discovery/SKILL.md` |
| Validating a variable-star candidate with ATLAS Forced Photometry (c/o bands) | `.agents/skills/ultra-atlas-photometry/SKILL.md` |
| Asked where a mission stands, or how runs compare | `.agents/skills/ultra-read-results/SKILL.md` |
| Asked to check someone else's record or a pull request that adds one | `.agents/skills/ultra-verify-record/SKILL.md` |
| Asked for a new mission, or about to change `missions/` or the compute code | `.agents/skills/ultra-new-mission/SKILL.md` |
| The person brings a report of a find, or you are about to repeat a claim you did not compute | `.agents/skills/ultra-prior-work/SKILL.md` |

## Commands

```sh
uv run ultra demo                    # whole pipeline on synthetic data, offline
uv run ultra status runs/<name>      # what is done, what comes next
uv run pytest                        # the harness's own tests
```

`ultra status` names the next command at every step.

## What to tell the person

Read `ultra-explain` first. At the end, in plain language:

- what was looked for, and why re-finding known objects matters before looking for unknown ones
- the table, and the verdict the locked rule gave
- what was not checked
- what a next run could do
- that the record is in `runs/<name>/`, that `ultra export` has copied it to `contributions/<name>/`, and that sharing it (a commit and a pull request) is theirs to decide

## When something is wrong with the harness or a skill

If a skill's instruction was unclear, or the harness let through something it should have stopped, say so in `report.md` under "Not verified", in a `### Harness and skills` sub-heading, and tell the person. That is a contribution too: see `CONTRIBUTING.md`.

## What the harness does not do for you

The gates recompute every number and compare the report's measured section with the program's text. They do not read your sentences for sense, and the wording check is a tripwire that is easy to pass while still misleading. Whether your two sections are honest is on you.
