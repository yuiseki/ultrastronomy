# History

What happened, in order, with the commit and the study or record that carry it. Facts only; what they mean is in `docs/discovery.md` and the studies themselves. Dates are UTC.

| When | Milestone | Commit | Where |
|---|---|---|---|
| 2026-11-23 | First rediscovery record on real data: a screen for nuclear transients in ZTF alerts | e36916d | `contributions/2026-11-23-first` |
| 2026-11-23 | Second mission: re-find catalogued periods of known variable stars | ebacb53 | `missions/ztf-known-periods` |
| 2026-12-01 | Flagged uncatalogued stars of the period search sit at one day, a third of a day and the lunar month: the observing schedule, not stars | d0a25bd, 2ff0e43 | `contributions/2026-12-01-claude`, `notebook/2026-12-01.md` |
| 2026-12-01 | Version 2 of the search, masking those frequencies, fixed before its code and first compared on paired runs | d65ffcd, 1b5f1d6, 3406b99 | `missions/ztf-known-periods-v2`, `contributions/2026-12-01-opencode-v1`, `-v2` |
| 2026-12-01 | Project opened to discovery: stages, candidate states, readiness criteria | 11d28a4, a55b3fe | `docs/discovery.md` |
| 2026-12-01 | The ten stars flagged by version 1 followed up: all rejected | d083a69 | `studies/2026-12-01-flagged-v1` |
| 2026-12-01 | Local ZTF DR24 HATS store; searches move from per-star downloads to local Parquet | 7a2a184, 8b85d5d | `studies/2026-12-01-hats-poc`, `studies/2026-12-01-hats-exploratory-discovery` |
| 2026-12-01 | First `independently_supported` object: ATLAS task 5424357 recovers the ZTF period of Gaia DR3 4408556953212027520 | ea41eb3 | `studies/2026-12-01-ztfdr-430213200005392-atlas-validation` |
| 2026-12-01 | Prior work found for that star: an automated classification without a period in Arévalo et al. (2026). Novelty checks extended to an all-catalogue VizieR search | 63fc3f6 | `studies/2026-12-01-ztfdr-430213200005392-literature-check` |
| 2026-12-01 | First VSX dossier (that star; later put on hold) | 7ccf5cb | `studies/2026-12-01-ztfdr-430213200005392-vsx-dossier` |
| 2026-12-01 | Human Action Queue, exploration registry, autonomous discovery skill | 5954599 | `HUMAN_QUEUE.md`, `studies/exploration-registry.json` |
| 2026-12-01 | Novelty-first breadth-first exploration adopted | 4dfcbcb | `.agents/skills/ultra-autonomous-discovery` |
| 2026-12-01 | ATLAS machine queue | 0aee066 | `src/ultrastronomy/atlas_queue.py`, `studies/atlas-job-queue.json` |
| 2026-12-01 | Further `independently_supported` objects: Gaia DR3 4408609661049194368 (task 5424960), 4408522284236062592 (task 5425086), 4409349323138564352 (task 5425223) | 92fe847, 553de16, 9d4f9e4 | the three `*-atlas-validation` studies |
| 2026-12-02 | VSX dossier for Gaia DR3 4408522284236062592 (HQ-003) | c7da38e | `studies/2026-12-02-ztfdr-430213100004619-vsx-dossier` |
| 2026-12-01 23:08 | First VSX submission, HQ-003, by the maintainer (a person). Revision id 853640, awaiting moderation. Not `externally_confirmed` | 36f5115 (record) | `HUMAN_QUEUE.md` |

By 2026-12-02: 13 HATS patches, 10,859 stars searched cumulatively, four objects `independently_supported`, ATLAS tasks 5425362 and 5425389 submitted and not yet validated. Open problems with the ledgers are in `studies/LEDGER_ISSUES.md`.
