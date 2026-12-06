# Research workflow

How research is actually carried out in this repository, as of 2026-12-02. This is the reference for rules that more than one skill needs; skills point here instead of repeating them. Where something is practice and not enforced by code, it says so.

`INITIAL_PROMPT.md` keeps the original aim. `docs/discovery.md` keeps the stage model and the readiness argument. `docs/history.md` lists what happened, with commits.

## Two tracks, run in parallel

| Track | What it does | Where it lives | Checked by |
|---|---|---|---|
| Rediscovery | Measures a search on objects whose answer is known: recall and flag rate | `missions/`, `runs/`, `contributions/` | The gates and `ultra verify --refetch`, which recompute every number |
| Exploratory discovery | Searches unexplored sky for periodic variables no catalogue lists, and validates what it flags | `studies/`, `studies/exploration-registry.json`, `HUMAN_QUEUE.md` | `ultra candidates` (structure only), each study's `reproduce.py`, and a person's review |

A new participant starts with rediscovery: it needs no local data, no account and no judgement, and it measures the method. An agent that has been told to explore does not start over with rediscovery and does not ask which mission to run: it continues from the registry's checkpoints (`ultra-autonomous-discovery`).

Rediscovery rules do not apply to studies, and the reverse: `measured.md`, the report's three fixed sections, the no-identifier rule for inferences and the announcement lint are gates of a rediscovery record. A study names its objects, because following up objects is its purpose.

## Exploration: novelty first, breadth first

- Sky is searched in patches. `ExplorationRegistry.check_overlap` (`src/ultrastronomy/exploration_registry.py`) refuses a patch that overlaps an explored one.
- Each patch is searched with the frozen version 2 search (`periods2`) on ZTF DR24 light curves with `catflags == 0` and at least 100 epochs, inside a magnitude range written in the patch's plan before the search. The range has varied by patch (13.5 to 19.0 in the skill; 15.5 to 18.2 from p006 on): the plan of each patch is the authority.
- After each patch: cheap local checks first (aliases, a brighter ZTF neighbour, the g band), then the novelty checks below for the survivors, then the next patch. Deep follow-up goes only to candidates that rank high on novelty.
- Prior-reported stars stay in the records with their scientific state; they leave the novelty priority list, not the science.

## Local HATS data

`src/ultrastronomy/hats_store.py` reads a local copy of ZTF DR24 in HATS Parquet form, at `$ULTRA_HATS_DIR` (default `tmp/data/hats/ztf_dr24` in the checkout; every untracked file lives under `tmp/`, `AGENTS.md`, "Where files go"). Partitions already on disk are reused before any new one is downloaded; downloads are checked against the published MD5 sums. The raw data never enters the repository. DuckDB is used for the queries; it and the other study dependencies install with `uv sync --extra studies`. Data locations come from `ULTRA_DATA_DIR`, `ULTRA_HATS_DIR` and `ULTRA_ATLAS_DIR` (`src/ultrastronomy/data_paths.py`).

## Many stars, one threshold

The number of trials is the cumulative number of stars searched across all patches of the exploration (`cumulative_n_searched` in the registry: eligible stars with at least 100 epochs inside each patch's magnitude range). It excludes rediscovery runs.

From patch p014 on, the level a star must pass is the sequential rule

    log10 FAP < -5 - log10(k (k + 1)) - log10(max(n_k, 1))

for the k-th patch of the exploration with n_k stars searched (`alpha_spending_log10_fap_threshold` in `src/ultrastronomy/exploration_registry.py`). Patch k spends the share 1/(k(k+1)) of a total alpha of 10^-5. The shares sum to less than one for any number of patches, so the family-wise error stays below 10^-5 (under the white-noise null, which is optimistic on real data) however long the exploration runs, and no patch's threshold depends on later ones. This rule decides survival.

Earlier rules, kept so old records can be read: patches p001 to p013 decided with the per-patch threshold `-(5 + ceil(log10 n_k))` and recorded the cumulative one, `-(5 + ceil(log10 N))` for the cumulative N at the time (`bonferroni_log10_fap_threshold`). The re-evaluation of their ten survivors under all three is `studies/2026-12-02-threshold-reevaluation/`: nine pass all; ZTFDR-482203300018724 fails the cumulative threshold at today's N and the sequential rule, and is not advanced on its ZTF signal alone.

## Four separate states

Every object followed up carries four states. They change for different reasons and are recorded in different places. Never infer one from another.

| Axis | Values | Recorded in | Changed by |
|---|---|---|---|
| Scientific support | `flagged`, `candidate`, `unresolved`, `independently_supported`, `rejected`, `externally_confirmed` | the study's `candidates.json` (`uv run ultra candidates <file>` checks the structure) | Evidence; `externally_confirmed` only by a person, after acceptance by the registering body |
| Novelty | `not_found_in_searched_catalogues`, `prior_automated_classification`, `prior_period_or_paper`, `insufficiently_checked` | the novelty study's report and evidence | Catalogue and literature checks |
| External registration | `not_submitted`, `submitted_awaiting_review`, `revision_requested`, `accepted`, `declined` | `HUMAN_QUEUE.md` | A person, from what VSX shows them |
| Human queue | `pending_human`, `on_hold`, `in_progress`, `waiting_external`, `completed`, `declined` | `HUMAN_QUEUE.md` | A person, or an agent preparing an item |

Object identity: the Gaia DR3 source id names an object; ZTF data-release ids name one light curve (one per band), so one object has several; HQ numbers name a human action. Informal labels such as "candidate #2" are not identifiers and have collided.

### Novelty checks and what they support

`not_found_in_searched_catalogues` requires all of: live VSX without an entry-number cut (60"), SIMBAD (15"), and an unrestricted VizieR cone search over all catalogues (5") that completed. A keyword sweep or a list of selected tables is useful but is not the all-catalogue search. If the all-catalogue search failed or timed out, the status is `insufficiently_checked`, whatever else was searched, and the report says which searches ran.

## Independent validation

Data counts as independent when it played no part in flagging the object: another survey (ATLAS forced photometry so far), not the other ZTF band alone. The validation plan (`plan.md`: what data, which test, what result moves the object to which state) is committed before that data is read. The search code is used unchanged on the new data.

### ATLAS forced photometry

Requests go through the machine queue `studies/atlas-job-queue.json`, managed by `src/ultrastronomy/atlas_queue.py`: one job per Gaia source and settings, duplicates refused. Job states: `queued`, `submitting`, `submitted`, `downloaded`, `validated`, `failed`. A job is saved as `submitting` before the request is sent, so an interrupted agent never sends it twice; a person or agent settles it with `resolve_submitting` after checking ATLAS. The queue file is saved atomically under a lock. A request is sent with `submit_atlas_task` and checked with `check_atlas_task`; nothing polls on its own. An agent checks pending tasks between patches and does not wait for them.

A request may be sent only when all hold:

- the person running the agent has approved ATLAS requests, for this request or by a standing approval they gave in their own instructions (see "Approvals");
- the object passed the novelty checks above, with no `insufficiently_checked`, and the ZTF `catflags == 0` period checks;
- its validation plan is committed;
- the queue has no job for it.

The token `FORCEDPHOT_API_TOKEN` is read from the environment by the code and never printed, logged or committed. The code sends it only over https to `fallingstar-data.com` under `/forcedphot/`, redirects included. Its presence is a credential, not an approval.

## Human Action Queue

`HUMAN_QUEUE.md` holds what only a person can do: scientific review before an external submission, the submission itself, recording an acceptance. Agents prepare items (values, figures, a dossier) and never wait on them: exploration continues.

### VSX submissions

- VSX accepts one submission at a time from a first-time contributor until the first is approved (`docs/aavso-vsx-requirements.md`).
- A submission has, after it is sent, a revision id and a status that VSX shows the submitter. That is `submitted_awaiting_review`. It is not `externally_confirmed`.
- If the moderators ask for changes: `revision_requested`, and the item returns to the person.
- On acceptance VSX assigns an OID. Then, and only then, a person may record `externally_confirmed` in the study's `candidates.json`, with the entry's URL.
- An agent never submits, never creates an account, and never records acceptance.

The first submission: HQ-003, Gaia DR3 4408522284236062592, sent by the maintainer at 2026-12-01 23:08 UTC, revid 853640, status `New` when last reported. The slot is in use.

## Approvals

Approvals are given by a person to the agent they run, in that person's own instructions or local configuration. This repository grants none, and a rule written here never approves anything by itself.

The maintainer has given their own agents, in their own environment, a standing approval for:

- ATLAS forced-photometry requests under the conditions above;
- checkpoint commits and pushes of research records to this repository's main branch.

That approval belongs to the maintainer's environment. It does not extend to other participants or their agents, who follow the instructions of the person running them; for a participant, committing and opening a pull request publishes under their name and is theirs to decide. Neither an API token nor git credentials in an environment are an approval.

Never approved for any agent: submitting to VSX or any catalogue or naming server, creating accounts, recording `externally_confirmed`, announcing a find.

## Budgets, checkpoints, interruption

- The person sets the budget: time, requests, compute. There is no budget command for studies; the agent keeps to it and stops when it is reached. AI usage left cannot be seen and is never estimated.
- Every computation over real data runs with memory and CPU limits.
- The registry holds a `checkpoint` per patch (`last_completed_stage` and the ids involved). An interrupted agent resumes from the last checkpoint, not from the start.
- Under a standing approval, an agent commits and pushes at each checkpoint: a finished patch, a finished validation, a ledger repair. A checkpoint commit holds what is finished; a partial computation is not committed as if it were done.

## What a check shows

| Check | Shows | Does not show |
|---|---|---|
| `uv run pytest`, CI | The software behaves as its tests say | Anything about the sky |
| `ultra gates`, `ultra verify --refetch` | A rediscovery record recomputes from data downloaded again | That the method is good |
| `ultra candidates` | A candidate file's states and transitions are well formed and each step cites evidence | That the evidence says what the step claims |
| A study's `reproduce.py` | The numbers come from the stated data and code | That the plan came before the data, unless it was committed first |
| Independent data under a plan committed first | The signal is not an artefact of the data that flagged it | That the object is new, or what it is |
| Registering body's acceptance | It is accepted into that catalogue | More than that |

Scientific evidence is the last three rows. Passing CI is never cited as evidence about an object.
