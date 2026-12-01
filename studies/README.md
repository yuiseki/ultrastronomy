# Studies

Follow-up of objects flagged by a search: one directory per study, `studies/<date>-<name>/`. A study never changes the records it starts from; it cites them.

| File | Written by | Holds |
|---|---|---|
| `plan.md` | the agent or person, before any new data is read | the objects, the checks in order, which result moves an object to which state, and whether the study is exploratory (designed after the objects' values were seen) |
| `candidates.json` | the agent or person | every object and every step of its history, with evidence; checked by `uv run ultra candidates studies/<name>/candidates.json` |
| `evidence/` | programs | what each check computed, with the source, retrieval time and hash of the data it read. No raw survey data |
| `report.md` | the agent or person | what was computed, what is inferred, what was not checked |

States, transitions and what each needs: `docs/discovery.md`. How to carry out a study: the `ultra-follow-up` skill.

A study whose objects all end `rejected` is a result: it says what that search's flags were.
