# ultrastronomy

Astronomy research with the AI usage you were not going to use anyway.

SETI@home put the idle time of millions of home computers to work on a scientific search. ultrastronomy does the same for idle AI usage. Point the agent you already use at this repository and give it a budget. It carries out a small, real piece of research on public sky data and leaves a record that someone else can check. No background in astronomy is needed.

## Why it exists

AI agents can now download survey data, run analyses and write reports. They also make confident mistakes. An agent might mistake the telescope's observing schedule for a star. It might move a threshold after seeing the data, or call something new without checking the catalogues. ultrastronomy is built on two ideas:

- **Make agents less wrong.** Programs, not agents, compute the numbers and apply the decision rules. A plan is committed and hashed before its data is read. A result counts once it has been recomputed from freshly downloaded data. Negative results are kept.
- **Make agents less lost.** [Agent Skills](https://agentskills.io/specification) and a plain [`AGENTS.md`](AGENTS.md) tell any agent what to do at each step, and what it must leave to a person.

"An AI flagged it" and "it is confirmed" are never the same statement here. Submitting an object to a catalogue is always a person's act.

## What it researches

- **Rediscovery** re-finds objects astronomers already know, to measure how well a simple, fixed method works. One example is re-finding the periods of catalogued variable stars in Zwicky Transient Facility (ZTF) light curves. Anyone can run a mission in about ten minutes.
- **Exploratory discovery** searches unexplored sky for periodic variable stars that no catalogue lists. It checks what it flags with independent data (ATLAS, TESS, Gaia DR4) and against published catalogues. A person then decides whether to submit it.

How both are done: [docs/research-workflow.md](docs/research-workflow.md).

## What has come out of it

As of December 2026:

- **The method was measured.** The first period search re-found 28 of 60 periods that other telescopes had measured. The stars it flagged as uncatalogued sat at one day and one lunar month. They were the observing schedule, not stars, and a second version now masks those frequencies ([RESULTS.md](RESULTS.md)).
- **The exploration ran at scale.** It made about 62,000 light-curve searches in 694 sky patches, with a false-alarm threshold that tightens as the search grows. 111 signals survived. Six were supported independently by ATLAS photometry. A person submitted one of them to the AAVSO Variable Star Index, where it awaits moderation.
- **Gaia DR4 changed the picture.** Gaia's fourth data release (December 2026) flags 106 of the 109 matched survivors as variable, and for several it lists a period that agrees with ZTF. All 11 survivors that earlier checks had found in no catalogue are among them. This is recorded as plainly as a discovery would be. The project now keeps Gaia DR4 locally for the explored sky, and has measured when a Gaia period can count as independent evidence.

What happened and when: [docs/history.md](docs/history.md). Objects that await a person: [HUMAN_QUEUE.md](HUMAN_QUEUE.md).

## Take part

You need Python 3.11 or later, [uv](https://docs.astral.sh/uv/) and git.

```sh
git clone https://github.com/yuiseki/ultrastronomy
cd ultrastronomy
uv run ultra demo
```

The demo runs the whole pipeline offline, on synthetic data, in seconds. For a real run, open your agent in this directory and say:

> Read AGENTS.md and take me through an ultrastronomy run. My budget is 30 minutes.

The agent locks a plan, makes about 50 small requests to public archives, and reports what it measured and what it could not verify. Sharing the resulting record as a pull request is your decision. Reports of a skill that confused your agent, or of a check that let something wrong through, are as welcome as runs. Runs have been completed with Claude Code, OpenCode and Qoder. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Read more

| | |
|---|---|
| [AGENTS.md](AGENTS.md) | Entry point for agents: missions, rules, skills |
| [docs/design.md](docs/design.md) | What the checks enforce, and what they cannot |
| [docs/discovery.md](docs/discovery.md) | From a flagged signal to a catalogue entry |
| [docs/gaia-dr4.md](docs/gaia-dr4.md) | The local Gaia DR4 store |
| [studies/](studies/) | Every exploratory study: plan, code, evidence, report |
| [evals/README.md](evals/README.md) | How agents fared, including attacks on the checks |

ultrastronomy shares the aims of [Claudestronomy](https://claudestronomy.com/) and adopts the scientific practices it lists. It is independent, and not affiliated with or endorsed by Claudestronomy or any AI provider.

## Licence

Code: Apache-2.0. Third-party data is not covered: see [DATA_NOTICE.md](DATA_NOTICE.md). The list of known nuclear transients is from Quintin et al. (2026), arXiv:2511.19016, CC BY 4.0.
