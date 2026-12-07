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
| 2026-12-05 | Exploration registry reached 386 completed patches and 53,274 eligible light-curve searches; unique-source count is not stored | 0a1064d | `studies/exploration-registry.json`, p386 |
| 2026-12-05 | Follow-up audit found a shared fifth-daily-harmonic alias signature in five high-flag patches; FAP calibration and HQ-003 novelty remain unresolved | 5e87dd0 | `studies/2026-12-05-reliability-followup/`, `studies/2026-12-05-vizier-hq003-batched/` |
| 2026-12-05 | Exploratory p387 searched an empty cone in the existing Npix 10943 partition; no sources or candidates, cumulative searches unchanged at 53,274 | 2101c72 | `studies/2026-12-05-hats-n5-10943-p387/` |
| 2026-12-05 | Exploratory p388 searched 8 eligible light curves in Npix 4319; no flags or candidates, cumulative searches 53,282 | 135cee7 | `studies/2026-12-05-hats-n5-4319-p388/` |
| 2026-12-05 | Exploratory p389 searched 22 eligible light curves in Npix 4319; no flags or candidates, cumulative searches 53,304 | fddc152 | `studies/2026-12-05-hats-n5-4319-p389/` |
| 2026-12-05 | Exploratory p390 searched 9 eligible light curves in Npix 4463; no flags or candidates, cumulative searches 53,313 | 47a893f | `studies/2026-12-05-hats-n5-4463-p390/` |
| 2026-12-05 | Exploratory p391 searched 22 eligible light curves in Npix 5025; no flags or candidates, cumulative searches 53,335 | f8bbf35 | `studies/2026-12-05-hats-n5-5025-p391/` |
| 2026-12-05 | Exploratory p392 searched 29 eligible light curves in Npix 5025; no flags or candidates, cumulative searches 53,364 | 66570f5 | `studies/2026-12-05-hats-n5-5025-p392/` |
| 2026-12-05 | Exploratory p393 searched 36 eligible light curves in Npix 4319; no flags or candidates, cumulative searches 53,400 | 9af815f | `studies/2026-12-05-hats-n5-4319-p393/` |
| 2026-12-05 | Exploratory p394 searched 9 eligible light curves in Npix 4319; no flags or candidates, cumulative searches 53,409 | 0b67de9 | `studies/2026-12-05-hats-n5-4319-p394/` |
| 2026-12-05 | Exploratory p395 searched 10 eligible light curves in Npix 4319; no flags or candidates, cumulative searches 53,419 | fadf698 | `studies/2026-12-05-hats-n5-4319-p395/` |
| 2026-12-05 | Exploratory p396 searched 10 eligible light curves in Npix 4319; no flags or candidates, cumulative searches 53,429 | 3e73505 | `studies/2026-12-05-hats-n5-4319-p396/` |
| 2026-12-05 | Exploratory p397 searched 13 eligible light curves in Npix 4319; no flags or candidates, cumulative searches 53,442 | 6207082 | `studies/2026-12-05-hats-n5-4319-p397/` |
| 2026-12-05 | Exploratory p398 searched 7 eligible light curves in Npix 4319; no flags or candidates, cumulative searches 53,449 | aeb1f86 | `studies/2026-12-05-hats-n5-4319-p398/` |
| 2026-12-05 | Exploratory p399 searched 12 eligible light curves in Npix 4319; no flags or candidates, cumulative searches 53,461 | 8c6184f | `studies/2026-12-05-hats-n5-4319-p399/` |
| 2026-12-05 | Exploratory p400 used a 0.16° cone, searched 34 eligible light curves in Npix 4319; no flags or candidates, cumulative searches 53,495 | 7f61247 | `studies/2026-12-05-hats-n5-4319-p400/` |
| 2026-12-05 | Exploratory p401 used a 0.16° cone, searched 45 eligible light curves in Npix 4319; no flags or candidates, cumulative searches 53,540 | 9abe956 | `studies/2026-12-05-hats-n5-4319-p401/` |
| 2026-12-05 | Exploratory p402 searched 53 eligible light curves in Npix 4463; one statistical flag matched an existing VSX variable and was rejected, cumulative searches 53,593 | 7b67652 | `studies/2026-12-05-hats-n5-4463-p402/` |
| 2026-12-05 | Exploratory p403 searched 56 eligible light curves in Npix 4463; one flag was rejected for r/g period mismatch and one remains unresolved with incomplete novelty checks, cumulative searches 53,649 | 97dce91 (plan), 60043b2 (results) | `studies/2026-12-05-hats-n5-4463-p403/` |
| 2026-12-05 | Exploratory p404 searched 14 eligible light curves in Npix 4319 with a 0.08° cone; no flags, cumulative searches 53,663 | 27d07b4 (plan), 19a15ef (results) | `studies/2026-12-05-hats-n5-4319-p404/` |
| 2026-12-05 | Exploratory p405 searched 15 eligible light curves in Npix 4319 with a 0.08° cone; no flags, cumulative searches 53,678 | 3688177 (plan), c611e47 (results) | `studies/2026-12-05-hats-n5-4319-p405/` |
| 2026-12-05 | One metadata-only CDS VizieR query for Gaia DR3 2512639538418479616 returned HTTP 404; catalogue inventory not obtained, novelty remains insufficiently checked | d201905 (plan), 44dc61b (result) | `studies/2026-12-05-gaia-2512639538418479616-vizier-check/` |
| 2026-12-05 | A second metadata-only query using the documented `-meta` syntax at the current VizieR UI route returned the generic CDS HTTP 404 page; no catalogue inventory or non-detection obtained | 2fcded9 (plan), 0e82e4b (result) | `studies/2026-12-05-gaia-2512639538418479616-vizier-current-metadata/` |
| 2026-12-05 | ATLAS tasks 5445522 and 5445523 completed: Gaia DR3 2828937044813337216 met the pre-registered independent-support criterion; Gaia DR3 2829307099195717504 remained unresolved | fddc152 | `studies/2026-12-05-gaia-2828937044813337216-atlas-validation/`, `studies/2026-12-05-gaia-2829307099195717504-atlas-validation/` |
| 2026-12-05 | Exploratory p489–p500 added 1,023 eligible searches (15 flags, 11 rejected, 4 unresolved); p500's 14.97 d r/g-matched source remains unresolved with incomplete all-catalogue novelty | p500 result `c0a799f` | `studies/2026-12-05-hats-n5-363-p489/`–`p500/`, `studies/exploration-registry.json` |
| 2026-12-05 | Two distinct bounded VizieR metadata routes (`TAP_SCHEMA.columns` POST and `tables/ALLSTANDARD` GET) each timed out once; no catalogue inventory or candidate non-detection was inferred | plans `4ccb25c`, `fb87579`; outcomes `cace32e` | `studies/2026-12-05-vizier-tap-schema/`, `studies/2026-12-05-vizier-allstandard-metadata/` |
| 2026-12-05 | HATS cadence/FAP pilot ran 1,000 white-noise nulls and 600 injections on five fixed sources; selected p020 source exceeded nominal FAP 0.05/0.01 rates, but 0/600 injections were captured by the nearby 0.19956 d alias | plan `1d1072e`, runner fix `2d18608`, supplemental plan/fix `a86bbfd`/`0b46754`; result `cace32e` | `studies/2026-12-05-hats-fap-alias-pilot/` |
| 2026-12-05 | Exploratory p501 searched 3 eligible light curves in Npix 4341 and produced no sequential-threshold flags; registry total is 501 patches and 56,994 eligible light-curve searches, with the source object size and SHA-256 recorded | `35c6b75` | `studies/2026-12-05-hats-n5-4341-p501/` |
| 2026-12-05 | Exploratory p502 searched 23 eligible light curves in Npix 1902; one r/g-period-matched candidate remains unresolved after a partial VizieR inventory returned an ADQL service error; cumulative total 57,017 searches | p502 result `e69e106` | `studies/2026-12-05-hats-n5-1902-p502/` |
| 2026-12-05 | p502 follow-up: exact-TIC TESS-SPOC and TGLC queries returned no rows; the pre-registered Gaia-ID TGLC request timed out after 60 s, leaving novelty and independent support unresolved; no retry or ATLAS request | `f9dc70a`, `4e1ad06` | `studies/2026-12-05-p502-independent-followup/` |
| 2026-12-05 | Exploratory p503 searched 15 eligible light curves in Npix 1902; no sequential-threshold flags, cumulative total 57,032 searches | `93a511e` (plan), `e916dc0` (result) | `studies/2026-12-05-hats-n5-1902-p503/` |
| 2026-12-05 | Batched MAST TGLC and TESS-SPOC exact-TIC queries for unresolved p489/p490/p492 candidates completed with zero rows (HTTP 200); no TESS coverage or variability absence inferred | `dc32e01`, `3c7d0e3` (plans), outcomes recorded after each query | `studies/2026-12-05-p489-p490-p492-tess-followup/` |
| 2026-12-05 | p500 TESS metadata request returned HTTP 200/14 rows, but parser failed before filtering TESS records; the parser was corrected after the one-shot budget and not rerun, so coverage remains unknown | plan `f1666ed`, outcome and parser correction `cace32e` | `studies/2026-12-05-p500-tess-coverage/` |
| 2026-12-05 | Harness review found the routine HATS patch loop is already deterministic and resource-bounded; scientific interpretation remains human-reviewed | `cace32e` | `studies/2026-12-05-deterministic-workflow/` |
| 2026-12-05 | Exploratory p504 searched one eligible light curve in Npix 4341; no sequential-threshold flag, cumulative total 57,033 searches | `13c0bd4` (plan), `f07933b` (result) | `studies/2026-12-05-hats-n5-4341-p504/` |
| 2026-12-06 | A bounded Gaia DR4 query linked the p502 candidate and its comparison source to probable counterparts with epoch-photometry flags; DataLink disconnected before returning series, so no independent period test was possible | `62710f5` (plan); outcome follows | `studies/2026-12-06-p502-gaia-dr4-epoch-followup/` |
| 2026-12-06 | Exploratory p505 searched 9 eligible curves in Npix 1902; no threshold flags, cumulative total 57,042 searches; cumulative registry remains 505 completed patches | `e4e173e` (plan), `ee91193` (selection rationale), `889da54` (result) | `studies/2026-12-05-hats-n5-1902-p505/` |

| 2026-12-06 | Exploratory p506 searched 16 eligible curves in Npix 1902; no threshold flags, cumulative total 57,058 searches; registry has 506 completed patches | `93c6ffa` (plan), `f1dbb5e` (result) | `studies/2026-12-05-hats-n5-1902-p506/` |

| 2026-12-06 | Exploratory p507 searched 7 eligible curves in Npix 4341; no threshold flags, cumulative total 57,065 searches; registry has 507 completed patches | `c85e34a` (plan), `ec264e1` (result) | `studies/2026-12-05-hats-n5-4341-p507/` |

| 2026-12-06 | Exploratory p508 searched 22 eligible curves in Npix 1902; no threshold flags, cumulative total 57,087 searches; registry has 508 completed patches | `14214ac` (plan), `2f822ca` (result) | `studies/2026-12-05-hats-n5-1902-p508/` |

| 2026-12-06 | Exploratory p509 searched 17 eligible curves in Npix 1902; no threshold flags, cumulative total 57,104 searches; registry has 509 completed patches | `d0f70ec` (plan), `7de4dce` (result) | `studies/2026-12-05-hats-n5-1902-p509/` |

| 2026-12-06 | Exploratory p510 searched 8 eligible curves in Npix 4341; no threshold flags, cumulative total 57,112 searches; registry has 510 completed patches | `ada7245` (plan), `ee9b5dd` (result) | `studies/2026-12-05-hats-n5-4341-p510/` |

| 2026-12-06 | Exploratory p511 searched 22 eligible curves in Npix 1902; one raw flag (`ZTFDR-841211400001018`, 24.970669 d) was rejected for missing/mismatched clean g-band periodicity; cumulative total 57,134 searches and 511 completed patches | `0810727` (plan), `b269c5a` (result) | `studies/2026-12-05-hats-n5-1902-p511/` |

| 2026-12-06 | Exploratory p512 searched 12 eligible curves in Npix 4341; no threshold flags, cumulative total 57,146 searches; registry has 512 completed patches | `09b1bec` (plan), `28f9013` (result) | `studies/2026-12-05-hats-n5-4341-p512/` |

| 2026-12-06 | Exploratory p513 searched 5 eligible curves in Npix 1902; one raw flag (`ZTFDR-841206200007091`, 7.268575 d) was rejected for missing/mismatched clean g-band periodicity; cumulative total 57,151 searches and 513 completed patches | `4872a52` (plan), `7dc709f` (result) | `studies/2026-12-05-hats-n5-1902-p513/` |

| 2026-12-06 | Exploratory p514 searched 15 eligible curves in Npix 1902; no threshold flags, cumulative total 57,166 searches; registry has 514 completed patches | `d283e37` (plan), `8bb1dfa` (result) | `studies/2026-12-05-hats-n5-1902-p514/` |

| 2026-12-06 | Exploratory p515 searched 6 eligible curves in Npix 4341; no threshold flags, cumulative total 57,172 searches; registry has 515 completed patches | `58a4467` (plan), `e94de8e` (result) | `studies/2026-12-05-hats-n5-4341-p515/` |

| 2026-12-06 | Exploratory p516 covered an empty cone in Npix 1902 (0 eligible curves); cumulative searches remain 57,172 while the registry records 516 completed patches | `00c3c15` (plan), `bb3bbd8` (result) | `studies/2026-12-05-hats-n5-1902-p516/` |

| 2026-12-06 | Exploratory p517 searched 21 eligible curves in Npix 1902; one raw flag (`ZTFDR-841210300006048`, 0.502862 d, `log10(FAP)` −110.453) was rejected as alias/schedule; cumulative total 57,193 searches and 517 completed patches | `886a26e` (plan), `3b4a6ad` (result) | `studies/2026-12-05-hats-n5-1902-p517/` |

| 2026-12-06 | Exploratory p518 searched 9 eligible curves in Npix 4341; no threshold flags, cumulative total 57,202 searches; registry has 518 completed patches | `657c6b1` (plan), `803f47d` (result) | `studies/2026-12-05-hats-n5-4341-p518/` |

| 2026-12-06 | Exploratory p519 searched 18 eligible curves in Npix 1902; no threshold flags, cumulative total 57,220 searches; registry has 519 completed patches | `93fa785` (plan), `8a2ced3` (result) | `studies/2026-12-05-hats-n5-1902-p519/` |

| 2026-12-06 | Exploratory p520 searched 15 eligible curves in Npix 1902; one unresolved ZTF two-band signal, cumulative total 57,235 searches and 520 completed patches | `1c54d6d` (plan), `ae2576b` (result) | `studies/2026-12-05-hats-n5-1902-p520/` |
| 2026-12-06 | Exploratory p521 searched 4 eligible curves in Npix 4341; no threshold flags, cumulative total 57,239 searches and 521 completed patches | `a210bc8` (plan), `f35a708` (result) | `studies/2026-12-05-hats-n5-4341-p521/` |
| 2026-12-06 | Exploratory p522 searched 15 eligible curves in Npix 1902; no threshold flags, cumulative total 57,254 searches and 522 completed patches | `b473ee0` (plan), `b1c7e46` (result) | `studies/2026-12-05-hats-n5-1902-p522/` |
| 2026-12-06 | Exploratory p523 searched 12 eligible curves in Npix 4341; no threshold flags, cumulative total 57,266 searches and 523 completed patches | `f153457` (plan), `a1b0e31` (result) | `studies/2026-12-05-hats-n5-4341-p523/` |
| 2026-12-06 | Exploratory p524 had 120 r and 26 g curves in its selected cone, but zero eligible light curves; cumulative total remains 57,266, with 524 completed patches | `e118992` (plan), `89078d5` (result) | `studies/2026-12-05-hats-n5-1902-p524/` |
| 2026-12-06 | Exploratory p525 searched one eligible curve in Npix 1902; no threshold flags, cumulative total 57,267 searches and 525 completed patches | `4b67eee` (plan), `d3481e9` (result) | `studies/2026-12-05-hats-n5-1902-p525/` |
| 2026-12-06 | Exploratory p526 searched 7 eligible curves in Npix 4341; no threshold flags, cumulative total 57,274 searches and 526 completed patches | `a09371a` (plan), `4187150` (result) | `studies/2026-12-05-hats-n5-4341-p526/` |
| 2026-12-06 | Exploratory p527 searched 25 eligible curves in Npix 1902; no threshold flags, cumulative total 57,299 searches and 527 completed patches | `a624a01` (plan), `5f5a6fc` (result) | `studies/2026-12-05-hats-n5-1902-p527/` |
| 2026-12-06 | Exploratory p528 searched 7 eligible curves in Npix 1902; no threshold flags, cumulative total 57,306 searches and 528 completed patches | `b1d7d7d` (plan), `7d18de0` (result) | `studies/2026-12-05-hats-n5-1902-p528/` |
| 2026-12-06 | Exploratory p529 searched one eligible curve in Npix 4341; no threshold flags, cumulative total 57,307 searches and 529 completed patches | `27e973f` (plan), `47caeec` (result) | `studies/2026-12-05-hats-n5-4341-p529/` |
| 2026-12-05 | Exploratory p530 searched 11 eligible curves in Npix 1902; no sequential-threshold flags, cumulative total 57,318 searches and 530 completed patches | `ee8590e` (plan), `364ce41` (result) | `studies/2026-12-05-hats-n5-1902-p530/` |
| 2026-12-05 | Exploratory p531 cone in Npix 1902 contained 96 r and 2 g light curves but zero eligible r-band curves; no flags, cumulative total remains 57,318 across 531 patches | `834026f` (plan), `b7d4ed2` (result) | `studies/2026-12-05-hats-n5-1902-p531/` |
| 2026-12-06 | Reconciled ATLAS queue: the dated 5 supported / 3 unresolved / 2 queued snapshot predates completion of two jobs; current queue is 6 supported / 4 unresolved / 0 queued. Registry priority cohort contains 11 IDs and is counted separately. | `a2c66ae` (plan), `38fdb45` (result) | `studies/2026-12-06-atlas-queue-reconciliation/` |
| 2026-12-06 | Post-hoc p520 VizieR audit found OVERFLOW and nested ERROR despite HTTP 200; the old novelty-completion check was unsound, and future generated patch scripts now reject those statuses | `9c10d31` | `studies/2026-12-06-p520-vizier-audit/`, `src/ultrastronomy/vizier_response.py` |
| 2026-12-06 | One planned MAST TESSCut metadata request for the p490 coordinate returned sectors 0019, 0059, 0073, and 0086; no products or light curves were retrieved, and candidate status is unchanged | `c2e8075` (plan); outcome recorded in follow-up commit | `studies/2026-12-06-p490-tesscut-coverage/` |
| 2026-12-06 | Retrieved one 11×11 Sector 0019 TESSCut cube for p490. Pixel-wise exploratory fitting found a field-wide phase-coherent response with modest target-centered contrast; independent validation remains inconclusive. Two background-handling interpretations were corrected explicitly; novelty and candidate states unchanged. | `5b733ee` (retrieval plan), `b45c5e2` (exploratory correction plan), `d2d985e` (study record) | `studies/2026-12-06-p490-tesscut-photometry/` |
| 2026-12-05 | A preplanned p492 Sector 19 TESSCut follow-up (1,124 quality-zero cadences, 25.04 days) did not recover the ZTF period as the full-range maximum and showed no target-centered amplitude contrast; result is inconclusive, with candidate and novelty states unchanged | `479a88b` (plan), `9bf2c94` (WCS implementation correction), `1e60944` (result) | `studies/2026-12-06-p492-tesscut-followup/` |
| 2026-12-05 | A preplanned p489 Sector 19 TESSCut follow-up also failed full-range recurrence and localization rules; its full-range peak matches p492 at 2.634787 d in the same camera/CCD, a possible shared feature with cause untested. Candidate and novelty states unchanged. | `38e8377` (plan), `126faee` (scripts), `3454d9e` (result) | `studies/2026-12-06-p489-tesscut-followup/` |
| 2026-12-05 | A preplanned p489 Sector 19 TESSCut follow-up also failed the full-range recurrence and localization rules; same-sector p489/p492 full-range maxima coincide at 2.634787 d, a possible shared feature but not a confirmed cause. Candidate and novelty states unchanged. | `38e8377` (plan), `126faee` (scripts), `3454d9e` (result) | `studies/2026-12-06-p489-tesscut-followup/` |
| 2026-12-06 | Tested the distinct official CDS `cats.all` static-index route once; the exact HTTPS path returned 404. No index was obtained, no candidate query was made, and novelty states remain incomplete. | `534d2e3` (plan), `9dca3bc` (result) | `studies/2026-12-06-vizier-cats-all-index/` |

| 2026-12-06 | Exploratory p532 searched 14 eligible curves in Npix 4341; no threshold flags, cumulative total 57,332 searches and 532 completed patches | `d3a3249` (plan), `77d908b` (result) | `studies/2026-12-05-hats-n5-4341-p532/` |

| 2026-12-06 | Exploratory p533 searched 17 eligible curves in Npix 1902; no threshold flags, cumulative total 57,349 searches and 533 completed patches | `e7c1a50` (plan), `91b2aaa` (result) | `studies/2026-12-05-hats-n5-1902-p533/` |

| 2026-12-06 | Exploratory p534 searched 4 eligible curves in Npix 4341; no threshold flags, cumulative total 57,353 searches and 534 completed patches | `f03243b` (plan), `d496402` (result) | `studies/2026-12-05-hats-n5-4341-p534/` |

| 2026-12-06 | Exploratory p535 searched 26 eligible curves in Npix 1902; no threshold flags, cumulative total 57,379 searches and 535 completed patches | `fcb984b` (plan), `6f19913` (result) | `studies/2026-12-05-hats-n5-1902-p535/` |

| 2026-12-06 | Exploratory p536 searched 17 eligible curves in Npix 1902; no threshold flags, cumulative total 57,396 searches and 536 completed patches | `bd89713` (plan), `fc1d4d1` (result) | `studies/2026-12-05-hats-n5-1902-p536/` |

Historical snapshot (2026-12-02): 13 HATS patches and 10,859 light-curve searches; four objects were then recorded `independently_supported`, and two ATLAS tasks were pending. This is a dated snapshot, not the current registry status. The 2026-12-05 reliability audit and its current counts are in `studies/2026-12-05-reliability-followup/report.md`.

| 2026-12-06 | p537 searched 5 eligible curves in Npix 4341 and p538 searched 16 in Npix 1902; neither produced threshold flags; cumulative total 57,417 searches and 538 patches | `e5bd98d`/`1c81c09` (p537), `a3331c6`/`d5fada8` (p538) | `studies/2026-12-05-hats-n5-4341-p537/`, `studies/2026-12-05-hats-n5-1902-p538/` |

| 2026-12-06 | Post-hoc audit found incomplete unrestricted VizieR responses for all 11 recorded novelty-priority IDs; original candidate histories are preserved and all-catalogue novelty is not established | `031c64a` (plan), `053e650` (result) | `studies/2026-12-06-vizier-novelty-cache-audit/` |

| 2026-12-06 | One planned global-position ASU-TSV request for HQ-002 to `/viz-bin/asu-tsv` returned HTTP 404; no novelty status changed; current VizieR form uses `/cgi-bin/VizieR`, which motivates a separately planned endpoint test | `ee0a998` (plan), result in this study | `studies/2026-12-06-hq002-vizier-asu-tsv-feasibility/` |

| 2026-12-06 | One planned HQ-002 request to the current `/cgi-bin/VizieR` form returned HTTP 404; no query ran and novelty stayed unchecked | `36c294a` (plan), result in this study | `studies/2026-12-06-hq002-vizier-cgi-form-check/` |

| 2026-12-06 | VizieR mirror feasibility request for HQ-002 ended with `URLError` before receiving an HTTP response; novelty stayed unchecked | `8c511bb` (plan), result in this study | `studies/2026-12-06-hq002-vizier-astro-mirror-check/` |

| 2026-12-06 | p539 searched 18 eligible curves in Npix 1902 and produced no threshold flags; cumulative total 57,435 searches and 539 patches | `93c9632` (plan), `b84467c` (result) | `studies/2026-12-05-hats-n5-1902-p539/` |

| 2026-12-06 | p540 searched 18 eligible curves in Npix 4341 and produced no threshold flags; cumulative total 57,453 searches and 540 patches | `9c48dac` (plan), `c5063cd` (result) | `studies/2026-12-05-hats-n5-4341-p540/` |

| 2026-12-06 | One planned metadata-only asynchronous TAPVizieR job-creation request ended with `URLError` before receiving an HTTP response; no query ran and novelty stayed unchanged | `76f7ab2` (plan), result in this study | `studies/2026-12-06-vizier-tap-async-schema-pilot/` |

| 2026-12-06 | Retrospective registry audit summarized 540 patches / 57,453 searches and descriptive post-triage yield by partition; Npix 7832 ranked highest in candidate records per recorded compute hour, with strong selection-bias limits | `fd62ccd` (plan), result in this study | `studies/2026-12-06-exploration-yield-audit/` |

| 2026-12-06 | p541 searched 1 eligible curve in Npix 1902 and produced no threshold flags; cumulative total 57,454 searches and 541 patches | `f8120d1` (plan), `9598da2` (result) | `studies/2026-12-05-hats-n5-1902-p541/` |

| 2026-12-06 | Bounded Gaia DR4 follow-up linked the p502 candidate and comparison to probable counterparts with epoch-photometry flags; DataLink disconnected before returning time series | `62710f5` (plan), `9cec2c5` (outcome) | `studies/2026-12-06-p502-gaia-dr4-epoch-followup/` |

| 2026-12-06 | p628 completed with 18 eligible light curves and no flags; cumulative total 58,408 searches | `e5fc358` (plan), `392a3d5` (result), `3fe3156` (reconciliation) | `studies/2026-12-05-hats-n5-1902-p628/` |

| 2026-12-06 | p629 completed with 6 eligible light curves and no flags; cumulative total 58,414 searches | `772be74` (plan), `5bc4920` (result) | `studies/2026-12-06-hats-n5-1902-p629/` |

| 2026-12-06 | p630 completed with 2 eligible light curves and no flags; cumulative total 58,416 searches | `c45fda4` (plan), `06f85a7` (result) | `studies/2026-12-06-hats-n5-4341-p630/` |

| 2026-12-06 | Post-hoc fixed-period TESS pixel diagnostic found a spatially broad 2.634787 d component in all three p489/p490/p492 Sector 19 cutouts on Camera 1 / CCD 2; candidate states unchanged | `d9d213a` (plan), outcome in this study | `studies/2026-12-06-tess-s19-common-period/` |

| 2026-12-06 | p631 searched 14 eligible curves in Npix 1902 and p632 searched 21; neither produced threshold flags; cumulative total 58,451 searches and 632 patches | `bc01422`/`4a0321e` (p631), `13a9986`/`cff5f1d` (p632) | `studies/2026-12-06-hats-n5-1902-p631/`, `studies/2026-12-06-hats-n5-1902-p632/` |

| 2026-12-06 | p633 searched 10 eligible curves in Npix 4341 and produced no threshold flags; cumulative total 58,461 searches and 633 patches | `2fd5733` (plan), `0abffc2` (result) | `studies/2026-12-06-hats-n5-4341-p633/` |

| 2026-12-06 | p634 searched 17 eligible curves in Npix 4341 and produced no threshold flags; cumulative total 58,478 searches and 634 patches | `a20ae54` (plan), `6d2e551` (result) | `studies/2026-12-06-hats-n5-4341-p634/` |

| 2026-12-06 | p635 searched 15 eligible curves in Npix 1902 and produced no threshold flags; cumulative total 58,493 searches and 635 patches | `4be03f5` (plan), `0d9dfdb` (result) | `studies/2026-12-06-hats-n5-1902-p635/` |

| 2026-12-06 | A separately preregistered single China-VO VizieR all-catalogue request for HQ-002 ended with `URLError` before an HTTP response; novelty remains unchecked | `280d96a` (plan), outcome recorded in this study | `studies/2026-12-06-hq002-chinavo-vizier-check/` |

| 2026-12-06 | A preregistered one-request Gaia DR3 variability-flag cross-check for six ATLAS-supported sources returned HTTP 503 before CSV; candidate and novelty states unchanged | `27e2e8d` (plan), outcome recorded in this study | `studies/2026-12-06-atlas-supported-gaia-dr3-variability-crosscheck/` |

| 2026-12-06 | p636 searched 0 eligible curves in Npix 4341; no flags and cumulative total unchanged at 58,493 searches | `9461686` (plan), `7b12713` (result) | `studies/2026-12-06-hats-n5-4341-p636/` |

| 2026-12-06 | p637 searched 13 eligible curves in Npix 4341 and produced no threshold flags; cumulative total 58,506 searches | `2670a6a` (plan), `2190e04` (result) | `studies/2026-12-06-hats-n5-4341-p637/` |

| 2026-12-06 | p638 searched 18 eligible curves in Npix 4341 and produced no threshold flags; cumulative total 58,524 searches | `f34ef39` (plan), `18f7689` (result) | `studies/2026-12-06-hats-n5-4341-p638/` |

| 2026-12-06 | p639 searched 10 eligible curves in Npix 4341 and produced no threshold flags; cumulative total 58,534 searches | `d48e43d` (plan), `3edb124` (result) | `studies/2026-12-06-hats-n5-4341-p639/` |

| 2026-12-06 | p640 searched 16 eligible curves in Npix 4341 and produced no threshold flags; cumulative total 58,550 searches | `07875dc` (plan), `48269e6` (result) | `studies/2026-12-06-hats-n5-4341-p640/` |

| 2026-12-06 | A preregistered one-request Gaia DR3 variability-flag check through ARI TAP returned HTTP 400 before CSV; cause undetermined and source/candidate states unchanged | `7428e84` (plan), outcome in this study | `studies/2026-12-06-atlas-supported-gaia-dr3-variability-ari/` |

| 2026-12-06 | A preregistered one-request Gaia@AIP DR3 source-position check returned HTTP 502 without rows; neighbour attribution and candidate states remain unchanged | `fa25172` (plan), outcome in this study | `studies/2026-12-06-gaia-4281707018268524928-neighbour-position-aip/` |

| 2026-12-06 | p641 searched 11 eligible curves in Npix 4341 and produced no threshold flags; cumulative total 58,561 searches | `338d0dc` (plan), `10db637` (result) | `studies/2026-12-06-hats-n5-4341-p641/` |

| 2026-12-06 | p642 searched 7 eligible curves in Npix 4341 and produced no threshold flags; cumulative total 58,568 searches | `9e669f7` (plan), `82a4c2d` (result) | `studies/2026-12-06-hats-n5-4341-p642/` |

| 2026-12-06 | p643 searched 8 eligible curves in Npix 4341 and produced no threshold flags; cumulative total 58,576 searches | `11a377f` (plan), `535efd3` (result) | `studies/2026-12-06-hats-n5-4341-p643/` |

| 2026-12-06 | p644 searched 6 eligible curves in Npix 4341 and produced no threshold flags; cumulative total 58,582 searches | `a4ce31d` (plan), `c411acf` (result) | `studies/2026-12-06-hats-n5-4341-p644/` |

| 2026-12-06 | p645 searched 14 eligible curves in Npix 1902 with no threshold flags; cumulative total 58,596 eligible searches | `20e74b9` (plan), `f1c871b` (result) | `studies/2026-12-06-hats-n5-1902-p645/` |

| 2026-12-06 | Preregistered p645 nightly-block pilot: 634/800, 366/800, and 98/800 null realizations fell below nominal FAP 0.05, 0.01, and 0.001; 477/480 injected strongest peaks recovered and 0/480 fell near the 0.199562 d alias. Eight sources were not verified constant, so this is not FAP calibration. | `04c5d06` (plan), `0679559` (batching), `c20f3df` (aggregation fix); report follows | `studies/2026-12-06-hats-alias-block-bootstrap-p645/` |

| 2026-12-06 | p646 searched 10 eligible curves in Npix 4341 with no threshold flags; cumulative total 58,606 eligible searches | `2137c24` (plan), `2f001d2` (result) | `studies/2026-12-06-hats-n5-4341-p646/` |

| 2026-12-06 | p647 searched 7 eligible curves in Npix 4341 with no threshold flags; cumulative total 58,613 eligible searches | `40e6923` (plan), `c339c08` (result) | `studies/2026-12-06-hats-n5-4341-p647/` |

| 2026-12-06 | p648 searched 17 eligible curves in Npix 4341 with no threshold flags; cumulative total 58,630 eligible searches | `1331111` (plan), `f1ffb77` (result) | `studies/2026-12-06-hats-n5-4341-p648/` |

| 2026-12-06 | Exploratory post-hoc phase comparison found outer-pixel phase differences ≤0.040 rad across p489/p490/p492 Sector 19 cutouts at the fixed 2.634787 d period; consistent with a shared time-locked component, but no cause identified and candidate states unchanged | `0435bd9` (plan), outcome in this study | `studies/2026-12-06-tess-s19-cross-cutout-phase/` |

| 2026-12-06 | A single bounded MAST Gaia DR3 Cone Search returned HTTP 200 but its VOTable parser reported `E04` and yielded no rows; neighbour attribution remains unresolved, with no retry or state change | `39ddce7` (plan), outcome recorded in this study | `studies/2026-12-06-gaia-4281707018268524928-neighbour-position-mast/` |

| 2026-12-06 | p649 searched 9 eligible curves in an unoverlapped cone of HATS Npix 4341; no sequential-threshold flags; cumulative 58,639 eligible searches across 649 patches | `a017864` (plan); result checkpoint | `studies/2026-12-06-hats-n5-4341-p649/` |

| 2026-12-06 | p650 exact object for Npix 6087 stopped pre-download at 1,556,818,714 bytes; separate p650 plan for Npix 10728 ran but its cone had no HATS rows (0 eligible), leaving cumulative eligible searches at 58,639 | `eae2de4` (plan); `5bcfe9a` (size stop); result checkpoint | `studies/2026-12-06-hats-n5-6087-p650/`, `studies/2026-12-06-hats-n5-10728-p650/` |

| 2026-12-06 | p651’s coverage-informed cone yielded 1,009 clean g-band series but zero r-band series with at least 20 clean epochs; no period test, cumulative searches remain 58,639 | `157cad4` (plan); result checkpoint | `studies/2026-12-06-hats-n5-10728-p651/` |

| 2026-12-06 | Bounded post-hoc p651-neighborhood diagnostic: 13,652 r-band catalogue rows, 88,712 clean epochs total, but zero sources with 20 clean epochs; no periods computed | `2895f32` (diagnostic plan); result checkpoint | `studies/2026-12-06-hats-n5-10728-rband-coverage-audit/` |

| 2026-12-06 | Partition-wide HATS Npix 10728 quality inventory: 50,397 r rows, 5,524 with ≥20 clean epochs, zero with ≥100; no period tests and no further cone search warranted under current cutoff | `9167a23` (plan); result checkpoint | `studies/2026-12-06-hats-n5-10728-partition-r-quality-audit/` |

| 2026-12-06 | p652 fetched one 77,050,057-byte Norder 6 HATS partition after size check and MD5 verification; its cone had zero eligible curves and no periods were tested | `91208d8` (plan); result checkpoint | `studies/2026-12-06-hats-n6-28846-p652/` |

| 2026-12-06 | p652 bounded cone check found no filterid 1/2 catalogue rows; no light curves or periods were available at that position | `f288905` (diagnostic plan); result checkpoint | `studies/2026-12-06-hats-n6-28846-p652-coverage-audit/` |

| 2026-12-06 | p653 searched 15 eligible HATS curves in Npix 6951; zero sequential-threshold flags; cumulative eligible searches 58,654 | `2a6e4de` (plan); result checkpoint | `studies/2026-12-06-hats-n5-6951-p653/` |

| 2026-12-06 | p654 searched 8 eligible HATS curves in Npix 6896; zero sequential-threshold flags; cumulative eligible searches 58,662 | `e0c68fc` (plan); result checkpoint | `studies/2026-12-06-hats-n5-6896-p654/` |

| 2026-12-06 | p655 searched 41 eligible HATS curves in Npix 10239; zero sequential-threshold flags; cumulative eligible searches 58,703 | `0c73e98` (plan); result checkpoint | `studies/2026-12-06-hats-n5-10239-p655/` |

| 2026-12-06 | p656 searched 308 eligible HATS curves in a non-overlapping 0.25° cone in Npix 10239; one unresolved signal passed the sequential threshold; cumulative eligible searches 59,011 | `936284e` (plan); result checkpoint | `studies/2026-12-06-hats-n5-10239-p656/` |

| 2026-12-06 | Exploratory p657 searched 32 eligible HATS r-band curves in the planned spatial gap in Npix 10239; no threshold flags or candidates; cumulative eligible searches 59,043 | `cf51304` (plan); result checkpoint | `studies/2026-12-06-hats-n5-10239-p657/` |

| 2026-12-06 | Exploratory p658 searched 154 eligible HATS r-band curves in the p655–p657 coverage gap in Npix 10239; no threshold flags or candidates; cumulative eligible searches 59,197 | `2a345af` (plan); result checkpoint | `studies/2026-12-06-hats-n5-10239-p658/` |


| 2026-12-06 | Independent follow-up of p656 found a close Gaia DR3 `VARIABLE` classification; TESS sectors 8/99 did not pass period or spatial criteria, and a single fixed-phase injection was recovered only in sector 99 without pixel dilution; the ZTF period remains unresolved and the source is not an unknown object | `ce70223` (pre-request plan); follow-up result | `studies/2026-12-06-ztfdr-415215400005173-independent-validation/` |

| 2026-12-06 | Exploratory p659 searched 11 eligible HATS r-band curves in a geometry-selected gap in Npix 4341; no threshold flags or candidates; cumulative eligible searches 59,208 | `8595d26` (plan); result checkpoint | `studies/2026-12-06-hats-n5-4341-p659/` |

| 2026-12-06 | Exploratory p660 searched 229 eligible HATS r-band curves in Npix 363; four threshold flags, one locally rejected and three unresolved with novelty incomplete; two IDs are a likely positional duplicate; cumulative eligible searches 59,437 | `0edd823` (plan); result checkpoint | `studies/2026-12-06-hats-n5-363-p660/` |

| 2026-12-06 | A bounded Gaia DR3 cross-match for the two p660 positional targets found one sub-0.06″ Gaia source per target; both are flagged `VARIABLE` and marked as having epoch photometry. The planned DataLink epoch request ended before an HTTP response and was not retried; periods remain independently unverified, novelty is incomplete, and neither is counted as unknown | `af5716e` (plan); `4b3cc77` (pre-data implementation correction); result checkpoint | `studies/2026-12-06-p660-gaia-epoch-followup/` |

| 2026-12-06 | Exploratory p661 searched 103 eligible HATS r-band curves in a non-overlapping cone in Npix 363; two threshold flags, one rejected by alias/g-band triage and one unresolved with novelty unchecked; cumulative eligible searches 59,540 | `ffd9987` (plan); result checkpoint | `studies/2026-12-06-hats-n5-363-p661/` |

| 2026-12-06 | Targeted follow-up of the p661 survivor found a 0.053″ VSX type-E entry and a matching Gaia DR3 `VARIABLE` classification; it is removed from the unknown-object priority list while the ZTF period remains unresolved. SIMBAD returned HTTP 400 and the CfA VizieR mirror timed out; full catalogue novelty remains incomplete | `b1c9c5d` (plan); result checkpoint | `studies/2026-12-06-ztfdr-702211200046320-novelty-screen/` |

| 2026-12-06 | p662 searched 116 eligible curves in a registry-selected gap in Npix 363; two crossed the sequential threshold, one failed g/r period agreement, and one unresolved source showed a 23.824 d same-survey period match; cumulative searches 59,656 | `fdf8656` (plan); result checkpoint | `studies/2026-12-06-hats-n5-363-p662/` |

| 2026-12-06 | A one-shot p662 novelty screen found a close Gaia DR3 source with `NOT_AVAILABLE` variability flag and no Gaia epoch photometry; VSX could not be parsed, SIMBAD returned HTTP 400, and VizieR returned non-parseable content, leaving novelty incomplete and no independent period validation | `ca066ef` (plan); result checkpoint | `studies/2026-12-06-ztfdr-702211100001981-novelty-screen/` |

| 2026-12-06 | p663 searched 107 eligible curves in a geometry-selected gap in Npix 363; one unresolved candidate passed local triage with matched r/g periods near 4.4305 d; cumulative searches 59,763 | `356255f` (plan); result checkpoint | `studies/2026-12-06-hats-n5-363-p663/` |

| 2026-12-06 | p663 pre-screen found a Gaia DR3 source 0.050″ from the target with no variability flag or epoch photometry; nearest VSX type-E source was 44.874″ away and is not the target; SIMBAD/VizieR remain unchecked | `8a80946` (plan); result checkpoint | `studies/2026-12-06-ztfdr-702215300007420-catalogue-prescreen/` |

| 2026-12-06 | A corrected single SIMBAD TAP query matched Gaia DR2 `204707384100581888` at 0.018″, consistent with the Gaia DR3 source position but without variability classification or period; VizieR remains incomplete | `6dadaa0` (plan); result checkpoint | `studies/2026-12-06-ztfdr-702215300007420-simbad-minimal-query/` |

| 2026-12-06 | Corrected p662 VSX XML (60″) and minimal SIMBAD TAP (15″) requests both completed with zero matches; Gaia DR3 metadata remains non-variable-classified, while VizieR remains incomplete, so novelty is not established | `c80ce09` (plan); result checkpoint | `studies/2026-12-06-ztfdr-702211100001981-corrected-catalogue-screen/` |

| 2026-12-06 | Preregistered p663 TESS follow-up retrieved sectors 19 and 86; neither period search nor a single fixed-phase HATS-amplitude injection recovered 4.430529 d, and pixel concentration failed in both sectors; the centroid was closer to the target than the known VSX neighbour, but independent support remains unresolved and novelty remains incomplete | `bec9528` (plan); result checkpoint | `studies/2026-12-06-ztfdr-702215300007420-tess-followup/` |

| 2026-12-06 | Exploratory p664 searched 2 eligible r-band curves at the geometry-selected maximum-clearance gap in Npix 4341; no threshold flags or candidates; cumulative searches 59,765 across 664 patches | `9d012d6` (plan); result checkpoint | `studies/2026-12-06-hats-n5-4341-p664/` |

| 2026-12-06 | p665 plan targeted the unsearched Npix 6087 tile, but the expected Parquet file was absent (directory existed but was empty); no time-series rows were read and no statistical trial or registry patch was recorded | `2ef4d5e` (plan), `5a4f24c` (failure record) | `studies/2026-12-06-hats-n5-6087-p665/` |

| 2026-12-06 | Exploratory p666 searched 34 eligible curves in Npix 6951; one r/g-matched 0.36514 d periodic signal passed local triage and remains unresolved with novelty incomplete; cumulative searches 59,799 over 665 completed patches | `a5b7bed` (plan); result checkpoint | `studies/2026-12-06-hats-n5-6951-p666/` |

| 2026-12-06 | Follow-up of p666 source found a Gaia DR3 `VARIABLE` source 0.214″ from the ZTF position; TESS sectors 22/72 did not recover the period, spatial concentration or the one-phase sensitivity injection, leaving support unresolved and novelty priority downgraded | `5ba976a` (pre-request plan); result checkpoint | `studies/2026-12-06-ztfdr-524208100000543-tess-validation/` |

| 2026-12-06 | Exploratory p667 searched 34 eligible curves in a geometry-selected, non-overlapping cone in Npix 6951; no sequential-threshold flags; cumulative searches 59,833 over 666 completed patches | `80b0407` (plan); result checkpoint | `studies/2026-12-06-hats-n5-6951-p667/` |

| 2026-12-06 | Exploratory p668 sampled a small cone in historically higher-yield Npix 1902, but found 22 r rows and zero eligible curves; no period trials, cumulative eligible searches remain 59,833 over 667 completed patches | `734c8ca` (plan); result checkpoint | `studies/2026-12-06-hats-n5-1902-p668/` |

| 2026-12-06 | Adaptive exploratory p669 searched 58 eligible curves in a separate Npix 6951 cone; no sequential-threshold flags; cumulative searches 59,891 over 668 completed patches | `6ce62a6` (plan); result checkpoint | `studies/2026-12-06-hats-n5-6951-p669/` |

| 2026-12-06 | Adaptive exploratory p670 searched 334 eligible curves in a 0.40° Npix 6951 cone; one r/g period-matched signal passed the sequential threshold and remains unresolved with novelty unchecked; cumulative searches 60,225 over 669 completed patches | `7bf2177` (plan); result checkpoint | `studies/2026-12-06-hats-n5-6951-p670/` |

| 2026-12-06 | Adaptive exploratory p671 searched 172 eligible curves in Npix 6951; three raw threshold flags were all rejected by alias/schedule or g-band mismatch checks, including a 0.199562 d alias-screen rejection; cumulative searches 60,397 over 670 completed patches | `c2b2714` (plan); result checkpoint | `studies/2026-12-06-hats-n5-6951-p671/` |
| 2026-12-06 | Exploratory p672 searched 350 eligible curves in a geometry-selected Npix 6896 cone; no curves crossed the locked sequential threshold. The first launcher attempt failed before reading data due to a path typo; the retry completed with the committed plan unchanged. Cumulative searches: 60,747 over 671 completed patches. | `f76a43c` (plan); result checkpoint | `studies/2026-12-06-hats-n5-6896-p672/` |

| 2026-12-06 | Exploratory p673 searched 173 eligible curves in Npix 6896; two threshold flags had matching r/g periods but were rejected by the preregistered alias/schedule triage. Cumulative searches: 60,920 over 672 completed patches. | e1bbd6a (plan); result checkpoint | studies/2026-12-06-hats-n5-6896-p673/ |

| 2026-12-06 | Exploratory p674 searched 230 eligible curves in Npix 6896; one threshold flag failed the clean g-band period-match rule. Cumulative searches: 61,150 over 673 completed patches. | 36d46e0 (plan); result checkpoint | studies/2026-12-06-hats-n5-6896-p674/ |
| 2026-12-06 | Exploratory p675 searched 23 eligible curves in Npix 363; no signals crossed the locked sequential threshold. Cumulative searches: 61,173 over 674 completed patches. | a7c85cc (plan); result checkpoint | studies/2026-12-06-hats-n5-363-p675/ |

| 2026-12-06 | Preregistered and performed one-shot VSX/SIMBAD/Gaia identity screen for p670 survivor. Gaia DR3 counterpart at 0.031″ has `NOT_AVAILABLE` variability flag and no epoch photometry; VSX JSON parsing failed, SIMBAD timed out, and VizieR was not retried. Candidate remains unresolved with novelty incomplete; no ATLAS request. | `05bc1bf` (preregistered plan); result checkpoint | `studies/2026-12-06-ztfdr-524208400004042-novelty-screen/` |

| 2026-12-06 | Preregistered MAST/TESS follow-up for p670 survivor; five sectors available, earliest/latest S22/S72 analyzed. Neither recovered 5.787146 d or passed pixel-concentration screen. One fixed-phase undiluted injection was also not recovered; outcome is inconclusive and candidate stays unresolved. | `849c0f7` (plan); result and analysis fixes; `0f2ec11` (injection preregistration) | `studies/2026-12-06-ztfdr-524208400004042-tess-followup/` |

| 2026-12-06 | Three preregistered exact web searches for p670 candidate's ZTF ID, Gaia DR3 ID, and coordinates plus period returned no results. This is not an exhaustive literature check; novelty remains insufficiently checked and state unchanged. | `b44ce36` (plan); result checkpoint | `studies/2026-12-06-ztfdr-524208400004042-literature-search/` |
| 2026-12-06 | Exploratory continuation of p670 TESS follow-up analyzed all three remaining previously listed sectors (45, 46, 49). None recovered the ZTF period or met pixel-localization criteria; the fixed single-phase injections also failed, leaving sensitivity and the candidate unresolved. | 20c7976 (plan); result checkpoint | studies/2026-12-06-ztfdr-524208400004042-tess-remaining-sectors/ |
| 2026-12-06 | One preregistered Gaia DR3 query through the ESA Archive placed neighbour `4281707018265731072` 0.1848″ from the nearby ZTF source, whose weak best period does not match the target's 0.312283 d signal. This strengthens positional attribution to the target-centred ZTF source but does not resolve ATLAS aperture blending; novelty remains incomplete. | bc40748 (plan); result checkpoint | studies/2026-12-06-gaia-4281707018268524928-neighbour-position-esa/ |
| 2026-12-06 | Three preregistered exact literature queries for Gaia DR3 4281707018268524928 / ZTFDR-488212400034592 returned no results in the web search interface; novelty remains insufficiently checked. | b63b2b5 (plan); result checkpoint | studies/2026-12-06-ztfdr-488212400034592-literature-search/ |
| 2026-12-06 | Exploratory p676 searched 38 eligible curves in Npix 363; three crossed the locked sequential threshold, two passed local triage with matching r/g periods and remain unresolved, and one was rejected for alias/g-band mismatch. Cumulative searches: 61,211 over 675 completed patches. | `c806870` (plan); result checkpoint | `studies/2026-12-06-hats-n5-363-p676/` |
| 2026-12-06 | One-shot p676 identity screen found a VSX type-E Gaia DR3 counterpart 0.091″ from `ZTFDR-702211200001986`; scientific support remains unresolved, novelty incomplete, and the lead is deprioritized for unknown-object follow-up. SIMBAD timed out and Gaia TAP returned HTTP 503; neither was retried. | `fd16521` (plan); `d21c50e` (result) | `studies/2026-12-06-ztfdr-702211200001986-identity-screen/` |
| 2026-12-06 | One-shot p676 second-lead screen found VSX type-E and Gaia DR3 `VARIABLE` matches within 0.030″/0.0641″. This lowers unknown-object priority; no period recovery was tested, scientific support remains unresolved, and novelty is not exhaustive. SIMBAD timed out once and was not retried. | `9865f6a` (plan); result checkpoint | `studies/2026-12-06-ztfdr-702211200002993-identity-screen/` |
| 2026-12-06 | MOCServer target-cone inventory for Gaia DR3 4281707018268524928 returned 722 records but no individual VizieR catalogue table IDs; one direct VizieR all-catalogue request returned HTTP 404. Novelty remains incomplete; no state or ATLAS queue change. | `d1f7b2d` / `35386c5` / `a3ceadd` / `3d60bd7` / `187647e` | `studies/2026-12-06-ztfdr-488212400034592-vizier-moc-inventory/` |
| 2026-12-06 | Exploratory p677 searched 49 eligible curves in Npix 363; two crossed the locked threshold and both were rejected by frozen local triage. No survivor; totals are 61,260 eligible searches across 676 patches. | `fd8e214` (plan); result checkpoint | `studies/2026-12-06-hats-n5-363-p677/` |
| 2026-12-06 | Exploratory p678 searched 50 eligible curves in Npix 363; none crossed the locked sequential threshold. Totals are 61,310 eligible searches across 677 patches. | `5ae3ad7` (plan); result checkpoint | `studies/2026-12-06-hats-n5-363-p678/` |

2026-12-06: p679 completed 25 periodic trials and local triage, with one unresolved signal. Offline-mode/template mismatch interrupted the script before catalogue screening. It is recorded as an in-progress statistical trial, with no live external requests and no novelty claim. Future generated offline scripts are being corrected; the frozen p679 plan and script remain unchanged.

2026-12-06: Exploratory p680 searched 24 eligible curves in a separate Npix 10239 cone; no threshold flags. Registry total 61,359 eligible searches, 679 records including interrupted in-progress p679. `f79567f`.

2026-12-06: Exploratory p681 searched 19 eligible curves in Npix 6896; no threshold flags. Registry total 61,378 eligible searches over 680 records, including interrupted p679. `9c18b19`.

2026-12-06: Exploratory p682 searched 27 eligible curves in Npix 10239; no threshold flags. Registry total 61,405 eligible searches over 681 records, including interrupted p679. `cb153c5`.

2026-12-06: Exploratory p683 searched 11 eligible curves in Npix 6896; no threshold flags. Registry total 61,416 eligible searches over 682 records, including interrupted p679. `16b1be6`.

2026-12-06: Exploratory p684 searched 39 eligible curves in Npix 10239; no threshold flags. Registry total 61,455 eligible searches over 683 records, including interrupted p679. `1a2f14c`.

2026-12-06: Exploratory p685 searched 34 eligible curves in Npix 10239; no threshold flags. Registry total 61,489 eligible searches over 684 records, including interrupted p679. `2062ad8` (plan); `821ef6a` (result).

2026-12-06: Exploratory p686 searched 16 eligible curves in a non-overlapping cone in Npix 6896; no threshold flags or unresolved candidates. Registry total 61,505 eligible light-curve trials over 685 records: 684 completed and p679 still in progress. Unique celestial-object count is not available from this total. Plan `f9e8fa9`; result `13a1e2a`.

2026-12-06: Exploratory p687 searched 14 eligible curves in a non-overlapping cone in Npix 6951; no threshold flags or unresolved candidates. Registry total 61,519 eligible light-curve trials over 686 records: 685 completed and p679 still in progress. Unique celestial-object count is not available from this total. Plan `7dc6558`; result `05b3a7f`.

2026-12-06: Prepared a bounded future VizieR inventory-and-batch feasibility check for HQ-005. The official service page still reports degraded access, so no request was made; the candidate remains `insufficiently_checked`. The plan caps the follow-up at one inventory request and 32 table-query requests, with strict coverage/completion gates. See `studies/2026-12-06-hq005-vizier-batched-search-plan/`.

2026-12-06: Preregistered a one-request exploratory VizieR `J/*` wildcard pilot for HQ-005 using the documented category selector on the CfA mirror. This is a partial literature-catalogue screen only; it cannot satisfy the unrestricted all-catalogue novelty gate. See `studies/2026-12-06-hq005-vizier-j-wildcard-pilot/`.

2026-12-06: The HQ-005 `J/*` pilot returned HTTP 200 with an empty body (0 bytes), so the response could not be parsed and no catalogue conclusion is possible. It was not retried; novelty remains `insufficiently_checked`. See `studies/2026-12-06-hq005-vizier-j-wildcard-pilot/report.md`.

2026-12-06: Retrospective comparison of p489/p490/p492 TESS summaries found p489 and p492 share the same recorded 2.634787-day full-range maximum on Sector 19 camera 1/CCD 2. Existing localization statistics use each target's separate ZTF-locked period and do not test the shared peak's location; cause remains unresolved. `33cbe41` plan; see `studies/2026-12-06-p489-p490-p492-tess-common-mode/`.
2026-12-06: Exploratory p688 searched 45 eligible curves in a non-overlapping cone in Npix 10239; none crossed its sequential threshold. Registry total 61,564 eligible light-curve trials over 687 records: 686 completed and p679 remains in progress. Unique-source count is not available. Plan `72d22be`; result `96b20a1`.

2026-12-06: Three domain-restricted web-index searches for HQ-005's Gaia DR3 ID, ZTF ID, and coordinates plus period returned no indexed results; the NASA ADS interface itself was not queried successfully and no paper was opened. This is inconclusive and does not establish novelty. See `studies/2026-12-06-hq005-exact-literature-search/`.

2026-12-06: Exploratory p689 searched 12 eligible curves in a separate non-overlapping cone in Npix 6896; none crossed its sequential threshold. Registry total 61,576 eligible light-curve trials over 688 records: 687 completed and p679 remains in progress. Unique-source count is not available. Plan `d09d190`; result `a06f1d4`.

2026-12-06: Exploratory p690 searched 39 eligible curves in Npix 10239; no threshold flags or unresolved candidates. Registry total 61,615 eligible light-curve trials over 689 records: 688 completed and p679 remains in progress. Plan `32bc86f`; result `2e1c9b6`.

2026-12-06: Exploratory p691 searched 15 eligible curves in Npix 6951; no threshold flags or unresolved candidates. Registry total 61,630 eligible light-curve trials over 690 records: 689 completed and p679 remains in progress. Plan `f8a13e0`; result `c47b54e`.

2026-12-06: Exploratory p692 searched 13 eligible curves in Npix 6896; no threshold flags or unresolved candidates. Registry total 61,643 eligible light-curve trials over 691 records: 690 completed and p679 remains in progress. Plan `bf5fecb`; result `13d9b02`.

2026-12-06: Exploratory p693 searched 45 eligible curves in Npix 10239; no threshold flags or unresolved candidates. Registry total 61,688 eligible light-curve trials over 692 records: 691 completed and p679 remains in progress. Plan `ee20ed7`; result `bcdd286`.

2026-12-06: A preregistered direct NASA ADS UI check for HQ-005 sent three exact public-interface requests; each returned HTTP 202 HTML without an inspectable result page. No literature conclusion follows, and candidate states remain unchanged. See `studies/2026-12-06-hq005-ads-ui-search/`.

2026-12-06: The p685 completion notification repeated an already recorded patch result (34 eligible curves, no sequential-threshold flags); no new registry entry or trial count was added. A bounded p694 follow-up found one Gaia DR3 source (`3913244557081247744`) 0.0576″ from the ZTF coordinate, with `phot_variable_flag=NOT_AVAILABLE`; this is positional information, not independent period support. The one VSX response and MAST TESSCut metadata response were not parsed, SIMBAD timed out, and no endpoint was retried. No TESS pixels or ATLAS photometry were requested; novelty remains `insufficiently_checked` and support `unresolved`. See `studies/2026-12-06-ztfdr-524207300001576-followup/`. The follow-up also identified the unsupported p694 `not_registered_in_vsx_simbad` field; issue 15 in `studies/LEDGER_ISSUES.md` records it without rewriting the historical result.

2026-12-06: p695 searched 4 eligible curves in Npix 10239, with zero sequential-threshold flags. The registry totals 61,705 eligible trials across 694 patch records (693 completed; p679 remains in progress); unique-object count is unavailable. Plan `35691b1`; result `987df37`. See `studies/2026-12-06-hats-n5-10239-p695/`.

2026-12-07: A local Gaia DR4 store for the explored sky (13 regions, 324 files, 42.25 GB, every file checked against the official MD5) replaced the overloaded archive services (`studies/2026-12-07-gaia-dr4-local-store/`). Re-evaluating the 111 candidate ids on it: Gaia DR4 flags 106 of 109 counterparts as variable, including all 11 earlier novelty candidates; 18 have an agreeing Gaia class-table period (`studies/2026-12-07-gaia-dr4-candidate-reevaluation/`). Novelty recorded in the registry's `novelty_reassessments` (d225672).

2026-12-07: `periods2` on Gaia sampling measured; after a main experiment whose plan could not succeed (T* = none, kept as recorded), an independent validation fixed the rule for counting a Gaia period as independent support at log10 FAP <= -3 off the precession comb (f166017, `studies/2026-12-07-gaia-dr4-periods2-evaluation/`).

2026-12-07 to 08: An alias judgement using Gaia's scan-angle diagnostics (SA) met its five pre-set conditions (`studies/2026-12-07-gaia-dr4-alias-judgement/`); formal adoption was deferred by the maintainer. On 5,095 catalogued 8-100 d variables, SA keeps 43 % of real periods Gaia re-detects on the comb (E1 met) but overall recovery is 6.5 % (E2 not met); adoption stays deferred (`studies/2026-12-08-gaia-dr4-alias-positive-controls/`). A local store of five variable-star catalogues was built for this and later use (`studies/2026-12-08-variable-star-catalogue-store/`).

2026-12-08: A Gaia-specific period search (`periods_gaia`, without the day and Moon masks) gained 1.96 percentage points against the 2 its stopping rule required; the mission stopped (`studies/2026-12-08-gaia-dr4-period-search/`).

2026-12-08: The validated Gaia rule applied to the candidates (exploratory): 15 move from `unresolved` to `independently_supported`; HQ-001 and the p146 target, already supported, also meet it (`studies/2026-12-08-gaia-dr4-support-application/`).
