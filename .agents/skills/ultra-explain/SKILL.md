---
name: ultra-explain
description: Tell a person with no astronomy background what an ultrastronomy run or exploration is doing, what it measured and what that is worth, in plain language and without overstating - before, during, and at the end. Use when the person asks what is happening, what a number or a word means, whether anything was found, whether the run was worth it, or when you write the final message of a run.
license: Apache-2.0
---

# ultra-explain

The record is for people who will check it. The explanation is for the person who gave their time and their AI usage. They should come away able to say what was done, and not believing anything the run did not show.

## When to use

- Before the run: the person asks what this is, or what they are agreeing to.
- During the run: a step takes minutes, or something failed.
- At the end: the final message. `AGENTS.md` lists what it must cover.
- Whenever they ask "did we find something?".
- During exploration: what a patch, a study or an object's state means.

## Inputs

- `missions/<mission>/README.md`: the question and why it matters.
- For a rediscovery run, `runs/<name>/measured.md`: the only source of numbers. For a study, its `evidence/` and `candidates.json`.
- Your own `claims.json` and `report.md`, once written: what you inferred and what was not checked.
- The person's language. Speak theirs. The record itself stays in English.

## Tools and data

- [references/glossary.md](references/glossary.md): each term of the harness in everyday words. Use those words, or simpler ones.
- `uv run ultra status runs/<name>`: where the run stands, for a progress line.
- `RESULTS.md`: what earlier runs found, if the person asks how theirs compares. Read the `ultra-read-results` skill first.

## Before the run

Say four things, in a few sentences:

1. What will be looked at: objects whose answer astronomers already know.
2. Why: a search that cannot re-find the known ones cannot be trusted on unknown ones, and nobody has yet measured how well this search does.
3. What it costs: the number of requests `ultra fetch` printed, the minutes that takes, and that it uses their AI usage for as long as you work. You cannot see how much usage they have left; do not guess.
4. What a rediscovery run will not do: it measures a search on known objects and does not look for new ones. That measurement is what makes the search for unknown objects, the project's other track, trustworthy (`docs/discovery.md`). Say this before they ask.

## While it runs

One line per step is enough: what just finished, what comes next, how long it usually takes. If something fails, say so at once and in the same tone: what failed, what you will try, and when you will stop trying.

## At the end

Lead with what was measured, in one or two sentences with the numbers that carry it. Then the verdict of the rule, then what you read into it, then what nobody checked, then what a next run could add. Close with where the record is and that sharing it is their decision.

Keep the three kinds of statement apart in speech as in the report: "the program measured", "I read this as", "nobody checked".

| The verdict | Say | Do not say |
|---|---|---|
| `supported` | "On this sample the search picked out the known objects more often than the others, by more than chance would explain" | "It works", "proven", any percentage of certainty |
| `rejected` | "On this sample the search flagged the others at least as often as the known objects. That is a result: it says this search does not separate them here" | "The run failed", "something went wrong" |
| `undecided` | "This sample was too small, or the difference too slight, to say. With this few objects that is the expected answer" | "No effect", "it doesn't work" |

## When they ask "did we find something?"

Answer the question that was asked. After a rediscovery run: no new object was found, and none was looked for. What the run found out is a number about a method, and that number did not exist before their run.

During exploration, answer with the object's four states (`docs/research-workflow.md`, "Four separate states") in plain words from the glossary, each separately: what the evidence supports, what the catalogue checks found, whether anything was submitted and what VSX has said, and what waits on a person. A submission awaiting review is not an acceptance, and nothing is `externally_confirmed` until a person records it after acceptance.

If background objects were flagged, say so plainly: how many, that each is one of several ordinary things, that nothing examined them, and that they are listed in the report. If the person wants to go further with one, read the `ultra-follow-up` skill before answering.

## When they bring a discovery story

People arrive having read that someone found something with an AI, and ask whether their run can do the same. Read the source itself and the `ultra-prior-work` skill before answering, then say three things.

1. What the source reports, at the stage it reports it: a candidate, a registered object, a confirmed one. Keep the author's own caveats.
2. What did the confirming in that story. It is rarely the AI: it is data that played no part in the first detection, people independent of the finders, and the body that registers such objects.
3. Where this project stands relative to it. The rediscovery missions measure how well a search works on objects that are already known. The exploration track searches unexplored sky and validates what it flags with independent data; `docs/history.md` says how far it has got. No object of this project is `externally_confirmed`.

Do not promise that runs lead to a find, and do not dismiss the story either.

## What a run is worth

Be accurate about the size of the contribution. One run is one sample of a few dozen objects. Its value is that it is checkable and that it adds to the others: the pooled table in `RESULTS.md` gets narrower intervals with every record. Do not inflate this, and do not apologise for it.

## Success

The person can say in one sentence what was measured and in one sentence what was not. They do not think an object was found or confirmed that was not, and they do not think their time was wasted for lack of one.

## Typical failures

- Opening with the caveats, so that the result never arrives. Result first, limits right after.
- Jargon without a translation: "recall", "stratum", "false-alarm probability", "magnitude".
- A number from memory. Every number you say is in `measured.md`.
- Enthusiasm the result has not earned: "exciting", "promising", "interesting". After a rediscovery run, "candidate" too; in a study, "candidate" is a state with the meaning in the glossary and nothing more.
- Reassurance the result has not earned either: calling `rejected` or `undecided` a problem and offering to fix it by changing the plan.
- Explaining why a particular object passed from what you happen to know about it.
- Saying or implying how much AI usage is left.
- Announcing that the record "will be published". It is exported to a folder; publishing is theirs.

## Verification

Read your message once as the person, who will repeat it to someone else. Would any sentence, repeated alone, say more than the run showed? Check each number against `measured.md`.

## Example

"Your run is finished. It looked at 13 variable stars whose periods other telescopes had already measured, and at 12 nearby stars that no catalogue lists as variable. The search re-found the known period for 6 of the 13 and flagged 2 of the 12 others. The rule you fixed beforehand calls that supported: the known ones were picked out more often than chance would explain, though with this few stars the margin is thin.

My reading: the search misses about half of the known variables, and a test with artificial signals suggests faint ones are the reason for some of that. Nobody checked the two flagged stars. Each could be a real variable that is missing from the catalogue, or an effect of when the telescope observed. They are listed in the report and nothing more is claimed about them.

Nothing new was found, and nothing new was looked for. What your run adds is one more measured sample of how well this search works, which the pooled results did not have. The record is in `runs/2026-11-23-alice/` and a copy for sharing in `contributions/2026-11-23-alice/`. Whether to share it is up to you."
