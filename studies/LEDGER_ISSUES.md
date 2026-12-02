# Ledger issues

Problems found in the research ledgers that are not fixed by editing a ledger: they need a new check, a person's decision, or a new study. Repairs that only align one ledger with the evidence already recorded are listed at the end, with the commit that made them.

Found in the audit of 2026-12-02. Each issue stays here until a commit closes it; closing means a link to that commit, not deletion.

## Open: need a new check or a study

1. HQ-003 was submitted with an incomplete novelty check. Its novelty report says the unrestricted VizieR 5" all-catalogue search timed out and was "not verified"; the dossier says it was replaced by 20 keyword sweeps and 21 targeted catalogue queries. The patch evidence nevertheless records `prior_literature_status: not_found_in_searched_catalogues`. The all-catalogue search should be run and its result recorded before any further claim of novelty for this star. If it finds a prior period, the person who submitted decides whether to amend the VSX submission. The same holds for ZTFDR-430212200004571 and ZTFDR-430211200007048, whose ATLAS tasks were submitted although `AGENTS.md` asked for novelty screening first.
2. The multiple-testing threshold that decided survival was the per-patch one. Each patch's `reproduce.py` keeps a star when `log10_fap < patch threshold`; the threshold for the cumulative number of stars searched is recorded (`passes_cumulative_threshold`) but never decides. All ten survivors so far also pass the cumulative threshold (the closest: ZTFDR-482203300018724 at -9.64 against -9), so no result changes. From now on the cumulative threshold decides (`docs/research-workflow.md`).
3. Patches p012 and p013 have no `plan.md` and no `report.md`; the novelty studies of ZTFDR-430212200004571 and ZTFDR-430211200007048 have no `plan.md`. A plan cannot be written after the fact. These are exploratory by necessity and are to be treated so.
4. `studies/2026-12-01-hats-n5-7832-p013/reproduce.py` hard-codes the study directory and origin of p011 (lines around 537, 589, 612). Running it again would write the wrong `study_dir`. The registry was corrected; the script is left as committed and must be fixed before it is rerun.
5. Informal candidate numbers collide. "#2" names ZTFDR-482203300018724 in the p006 report and ZTFDR-430213100004619 elsewhere; "#1 First-Slot" names HQ-002 in its ATLAS report and HQ-003 in `HUMAN_QUEUE.md`. These labels are not identifiers. The identifiers are the Gaia DR3 source id (one object) and the HQ number (one human action).
6. Two patch reports announce finds in their summary lines ("2 zero-prior novelty candidates discovered!", p006 and p007), and commit 5de476a says "discovers". This is the wording the project forbids. Past reports are not rewritten; new ones use the states.
7. Machine-specific absolute paths (a home directory under `/home/`) appear in about 40 committed files: the ATLAS queue's `local_file`, evidence files, `reproduce.py` scripts. Evidence and scripts are records and are not rewritten. New records use paths relative to `ULTRA_HATS_DIR` or the ATLAS data directory, named by environment variable.
8. The ATLAS queue's `sha256` for tasks 5424357, 5424960 and 5425086 is 16 hexadecimal characters, a truncation; the validation studies hold the full hashes. Not changed: the truncated values are what the queue recorded.
9. HATS studies import `duckdb`, which is not a declared dependency in `pyproject.toml`. A fresh checkout cannot rerun them without installing it.
10. HQ-002 and HQ-004 have only summary rows in `HUMAN_QUEUE.md`, no item sections with the values a person would need.
11. Some studies commit cached responses of external services (`evidence/external-cache.json`, up to about 4 MB, from VizieR, SIMBAD and others) and archival image cutouts (`plots/finding-chart-archival.png`, about 2 MB). `CONTRIBUTING.md` says no raw survey data in the repository. Whether these are within that rule, and within each service's terms for redistribution, has not been checked. Not removed: they are part of the records as committed.

## Repaired on 2026-12-02 (alignment with recorded evidence)

- `studies/atlas-job-queue.json`, task 5425223: status `submitted` changed to `validated`, with `local_file`, `sha256`, `verdict` and `validation_study` copied from that study's `evidence/atlas-validation.json`. `result_url` and `completed_at` are not in the evidence and stay null.
- `studies/exploration-registry.json`: `study_dir` of p012 and p013 pointed at p011; now at their own directories, which exist.
- `HUMAN_QUEUE.md` and the HQ-003 dossier README: the person's submission of HQ-003 to VSX recorded, with the revision id the person gave.
