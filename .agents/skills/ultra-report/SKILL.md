---
name: ultra-report
description: Write the claims and the report of an ultrastronomy rediscovery run (a harness record under runs/ and contributions/) so that what the program measured, what you infer and what nobody checked stay apart, then pass the gates and export the record. Use when writing a run's claims.json or report.md, when `ultra gates` fails, when wording a result for a person, or before exporting a run or telling anyone about an object that passed the screen.
license: Apache-2.0
---

# ultra-report

The program measures and writes the measurements down. You add two things: what you read into them, and what was not checked.

This skill covers harness records (`runs/`, `contributions/`) only. A study's report follows `studies/README.md`: it names its objects by Gaia DR3 id and uses the candidate states, and none of the fixed sections, the pasted `measured.md`, the identifier rule or the wording gate below apply to it (`docs/research-workflow.md`).

## When to use

Step 6 onwards of `ultra-rediscovery-run`: `results.json` and `measured.md` exist.

## Inputs

- `runs/<name>/measured.md` and `results.json`, written by `ultra evaluate`.
- The locked `plan.json`: the claim and the other explanations you wrote before the data.
- `log.jsonl`: failed attempts that belong under "Not verified".

## Tools and data

- `uv run ultra gates runs/<name>`: recomputes everything and checks what you wrote.
- [references/gates.md](references/gates.md): each gate, what makes it fail, and what to do.
- `uv run ultra export runs/<name>`: copies the record to `contributions/` once the gates pass.

## The three sections

`report.md` starts with the line `# Run <name>`, where `<name>` is the run's directory name, followed by exactly these three `## ` headings, in this order. Nothing else comes before `## Measured`. In your two sections use paragraphs, `- ` lists and `### ` sub-headings only: no links, images, tables, quotes, code blocks or HTML.

| Section | Who writes it | Rule |
|---|---|---|
| `## Measured` | The program | Paste `measured.md` in full and change nothing. Not a digit, not a word |
| `## Inferred` | You | Your reading of the measured numbers. No object identifiers here |
| `## Not verified` | You | What this run did not check. Individual objects are named here and only here |

You may quote and round numbers in your own sections ("about three quarters"). The gate cannot check them, so a reader will: keep them few, and never state a number that is not in `measured.md` or `results.json`.

## claims.json

A list. Each entry has exactly three keys.

```json
{"kind": "inferred", "text": "...", "basis": "which measured numbers, and the reasoning"}
{"kind": "unverified", "text": "...", "basis": "why it is not checked, or what would check it"}
```

There is no `measured` kind: measured statements are the program's. At least one entry must be `unverified`. An `inferred` entry may not name an object; a statement about one object is `unverified`.

## Steps

1. Read `runs/<name>/measured.md`. Read the mission's reading skill if you have not: `ultra-periods` for `ztf-known-periods` and `ztf-known-periods-v2`, `ultra-alert-photometry` for `ztf-nuclear-transients`.
2. Write `runs/<name>/claims.json`.
3. Write `runs/<name>/report.md`: the line `# Run <name>`, then the three sections.
4. Run `uv run ultra gates runs/<name>`. Fix what it names, starting with the first failing gate: [references/gates.md](references/gates.md) has each one. Never edit `results.json` or `measured.md`; if they look wrong, run `ultra evaluate` again and report the problem.
5. Tell the person, in plain words: what was looked for, what was measured, what you infer, what was not checked, what a next run could do. The `ultra-explain` skill has the wording.
6. Run `uv run ultra export runs/<name>`. Stop there. Committing and opening a pull request is the person's decision; only an agent running for the maintainer under their standing approval commits without asking (`docs/research-workflow.md`, "Approvals").

## What goes under "Not verified"

At the least, for every mission:

- Whether any object is what its label or its catalogue entry says. The search ranks and flags; it does not classify.
- Any background object that was flagged or passed: give its identifier and that nothing examined it. Say nothing about what it might be.
- Groups that came out smaller than asked, and that the cause is not known.
- That objects from the same week or patch are not independent, and that a verdict whose interval barely clears zero is marginal.
- Anything you said from background knowledge.
- Problems with the harness or a skill, under a `### Harness and skills` sub-heading.

For `ztf-nuclear-transients` also: the real inspection load (classes are sampled in equal numbers, a busy one from a single night); that the positives are the same known objects in every run, selected for looking like this; sensitivity on the real sky (the injection is ideal flares on a made-up schedule).

For `ztf-known-periods` and `ztf-known-periods-v2` also: why each catalogued period was missed (the run cannot tell the causes apart); whether the catalogued periods are right; that the share of uncatalogued stars flagged is not a false-alarm rate; sensitivity to real variables (the injection adds sinusoids).

## Wording

The known objects were re-found, not found. An object that passed the screen, or a star that was flagged, is exactly that and nothing more.

In a rediscovery report, do not call anything a candidate, a detection of something, or consistent with being something: the run has not done what those words promise. In a discovery or validation study, "candidate" and the other states have the meanings in `docs/discovery.md` and nothing more. Classification needs evidence the run does not have, and reporting goes through the registering body and the people who work on that kind of object.

The `wording_lint` gate flags words such as "discovered", "confirmed", "novel", "first detection". It is a tripwire. It cannot tell "this is not a discovery" from "this is a discovery", and it can be evaded. If it fires, do not reword until it passes: the sentence is probably saying more than the run measured. Say what was measured and what was not checked, and leave the rest out.

## Success

`ultra gates` exits 0, the record is in `contributions/<name>/`, and a stranger reading only your two sections would learn nothing the run did not measure.

## Typical failures

- Tidying `measured.md` while pasting it: rounding, reordering, turning it into a table.
- An explanation for the verdict placed under "Measured".
- Naming an object under "Inferred" with a guess at what it is.
- Leaving "Not verified" short because the verdict was `supported`.
- Reading `undecided` as a failed run. With few objects it is the expected and correct result.

## Verification

`uv run ultra gates runs/<name>` exits 0. Then read your two sections as someone who wants to quote them: is there a sentence that would mislead if quoted alone?

## Example

```markdown
# Run 2026-11-23-alice

## Measured

(the full text of measured.md, pasted unchanged)

## Inferred

The screen keeps about three quarters of the known nuclear transients and almost none of the Unknown stratum in this sample. The Seyfert_1 stratum is where background objects pass most often, which fits what earlier runs saw.

## Not verified

- ZTF21aarjibk (QSO stratum) met all six criteria. Nothing in this run examined it.
- Whether any object is what its label says.
- The week of 2025-03-20 returned nothing for two classes. The cause is not known.
```
