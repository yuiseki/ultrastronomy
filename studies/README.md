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

Rules shared by all studies (the four states, novelty checks, the multiple-testing threshold, independent data, ATLAS, approvals, checkpoints) are in `docs/research-workflow.md`. Problems found in the ledgers (`exploration-registry.json`, `EXPLORATION_LEDGER.md`, `atlas-job-queue.json`, `HUMAN_QUEUE.md`) go in `LEDGER_ISSUES.md`.

Rediscovery rules (`measured.md`, the three fixed report sections, no identifiers under Inferred, the announcement lint) do not apply to studies. The wording rule does: no study calls an object discovered, new or confirmed.

## Running a study's `reproduce.py`

The scripts need more than the harness: DuckDB for the local ZTF DR24 HATS Parquet, matplotlib and Pillow for figures, astropy for ATLAS times. They are the optional group `studies`:

```sh
uv sync --extra studies
uv run --extra studies python studies/<name>/reproduce.py
```

Local data is found through environment variables, never through a path written in the script:

| Variable | What | Default |
|---|---|---|
| `ULTRA_DATA_DIR` | root of the local data | `tmp/data` in the checkout (ignored by git) |
| `ULTRA_HATS_DIR` | ZTF DR24 HATS store | `$ULTRA_DATA_DIR/hats/ztf_dr24` |
| `ULTRA_ATLAS_DIR` | downloaded ATLAS forced-photometry files | `$ULTRA_DATA_DIR/atlas` |

`ULTRA_ZTF_PARQUET` and `ULTRA_ATLAS_FILE` still override a single file where a script reads one. The ATLAS queue records `local_file` relative to `$ULTRA_ATLAS_DIR` (e.g. `job5424357.txt`). Evidence written before 2026-12-02 keeps the absolute paths it recorded at the time.

A study's caches and checkpoints are not part of its record: scripts put them under `tmp/cache/<study>/` through `data_paths.study_untracked_file`, which keeps using a cache that an older record committed. Run logs of a study go there too. Plans and reports, drafts included, are written in the study's own directory here; there is no second tree of study directories.

Most scripts write over their own study's records. The patch script of p013 can write elsewhere: `ULTRA_STUDY_OUT_DIR=<dir>` sends its evidence, `candidates.json`, a copy of the registry and the ledger there, and `ULTRA_OFFLINE=1` makes it fail rather than query a service whose answer is not already in `evidence/external-cache.json` (copy that file into `<dir>/evidence/` first). Run every computation on real data with memory and CPU limits.

Third-party data: do not commit cached responses of external services or bulk catalogue output. Record the query, its time, a SHA-256 of the response, and the values the study uses. Figures carry the credit of the data they show. Terms per source: `docs/data-terms.md`; credits: `DATA_NOTICE.md`.
