---
name: ultra-prior-work
description: Read and record what others have already done or claimed - a paper, a blog post about a find, a news story, an open-source tool, a catalogue entry, another agent's report - grading each statement by who checked it, and keeping "reported", "confirmed" and "not checked" apart. Use when a person brings a discovery story, before proposing a mission or building a tool, when adding to docs/related-work.md, or before repeating any claim you did not compute yourself.
license: Apache-2.0
---

# ultra-prior-work

Inside a run, the program keeps measured and inferred apart for you. Outside a run nothing does. A sentence from a blog post, a number from a press release and a result from a refereed paper all arrive as text, and all are easy to repeat in the same confident voice.

## When to use

- A person shows you a report of a find and asks what it means, or whether ultrastronomy can do the same.
- Before the issue for a new mission: is the question already answered, is the tool already built?
- Whenever you write about a project, a paper or a case in this repository.

## Inputs

- The source itself, read in full. A summary of it, including one a person hands you, is a pointer to the source and not a substitute: open the original and check the summary against it.
- `docs/related-work.md`: what was already looked at, on which date, and how deeply.

## Tools and data

Whatever you have for reading web pages and repositories. Send nothing about the person to any service while searching.

For each source, note the date you read it and how far you went: the search result, the page, the methods section, the code, or a run of the code. `docs/related-work.md` states this for every entry, and so should you.

## Grade every statement

| Grade | It means | Say it as |
|---|---|---|
| Reported | The people who did the work say so, in their own channel | "Its authors report ..." |
| Checked by others, as reported | The authors name someone independent who checked it | "They state that X verified it" |
| Registered | A body whose job it is has accepted or designated it: the Minor Planet Center, the Transient Name Server, VSX | "It has the designation ..." after you saw the entry yourself |
| Refereed | Published after peer review | "Published in ..." |
| Reproduced here | This repository holds a record that recomputes it | "Recomputed in `contributions/...`" |
| Not checked | You looked and could not establish it | "Not checked", with what you looked at |

Two rules go with the table.

- Not found is not the same as not there. "I found no designation" says something about your search.
- A grade belongs to a statement, not to a source. One article can hold a registered fact, a reported number and a hope.

## Questions to put to a reported find

1. What exactly was found, and what would it be called at each stage? A candidate, an object with a provisional designation and a confirmed member of a class are three things.
2. What data produced the candidate, and what data confirmed it? Confirmation counts when it comes from data that played no part in forming the candidate.
3. How many things were tried? One match among a very large number of trials needs an account of how often chance alone gives a match.
4. Which numbers rest on an assumption? A size computed from brightness assumes a reflectivity; change the assumption and the size moves.
5. Who checked it that did not make it?
6. What did the AI do, specifically? "Found with an AI" can mean it wrote the search, or caught one bug, or drafted the text. Report the specific act, and nothing wider.
7. What is not published: the observations, the code, the cost, the false-alarm estimate?
8. Is it the same object or project as another one in the news? Similar stories from the same month are easily merged. Keep them apart until an identifier links them.

## Tools and projects

Before building anything, find out whether it exists.

- Read the documentation of the method, not only the landing page. Note the licence, what it needs to run, and what data it reaches.
- "Exists" and "does what we need under terms we can use" are separate findings. Record which you established.
- A tool you set aside goes into `docs/related-work.md` with the reason and the date, so that the next agent does not evaluate it again from zero.
- Prefer a maintained, tested library over your own code for anything where a silent error is likely: time scales, coordinate frames, orbit propagation, light-travel time, photometric systems.

## Writing it down

In `docs/related-work.md`: one entry per project or case, the date, how far you read, what it is in one sentence, the grade of each fact you state, and what it changes for this project. No counts or progress notes that will be stale next month.

Never write that this project is affiliated with, endorsed by or working with another project, a company or a person, unless the person you are working for tells you so and asks for it to be written.

## Success

A reader of your note can tell, for every statement, who vouches for it and how far you checked. Nothing in it would have to be withdrawn if the reported find turned out to be wrong.

## Typical failures

- Repeating a headline: "an AI discovered a dwarf planet". Compare with what the source says was found, by whom, and at what stage.
- Working from a summary without opening the source.
- "Unconfirmed" turned into "false", or "reported" into "confirmed".
- Copying a size, a distance or a count without the assumption or the definition behind it.
- Merging two objects, or two projects with similar names.
- Concluding that a tool does not exist from one search.
- Taking the scale of someone's computation as a requirement for this project.

## Verification

For each sentence you wrote about someone else's work, point to the place in the source that supports it. Sentences with no such place are removed or marked "not checked".

## Example

A person brings an article in which its author writes that he and an AI model found a candidate dwarf planet.

"Read on 2026-12-01, the article itself. Its author reports a distant minor planet found in 2025 survey data and then located in 13 public archive images from 2013 to 2019, with one orbit fitting all positions closely. Reported, not checked by me: the size of about 590 km, which assumes a reflectivity of 0.12, with a wider range given. He states that an astronomer of the survey's solar-system team verified the find and that it is filed with the Minor Planet Center; the article says it has no official designation yet, and I did not look for one. The specific contribution he attributes to the AI model is spotting a bug in the orbit code. One match among tens of billions of trial orbits is reported; the article gives no estimate of how often chance would produce one. Not published there: the observations, the code, the cost. So: a reported candidate, with independent archive data and a named expert behind it by the author's account, awaiting registration. Not a confirmed dwarf planet, and the article does not claim that either."
