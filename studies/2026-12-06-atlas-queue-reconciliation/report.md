# ATLAS queue reconciliation — result

**Status:** completed retrospective reconciliation. No ATLAS API requests were made.

## Counts

The current canonical queue contains **10 jobs, all `validated`: six `independently_supported` and four `unresolved`; zero jobs remain `queued`**. The previously expected **5 supported, 3 unresolved, 2 queued** tally was correct for the earlier pre-validation snapshot in [`atlas-queue-count.json`](../2026-12-05-reliability-followup/evidence/atlas-queue-count.json), whose queue hash is `b54c9a5b401fcd37999d7028255f3d9291958f2ca5272895a7ab902f69edd9b9`.

The two then-queued jobs have since completed. Gaia DR3 `2828937044813337216` (ZTFDR-598204100004979; ATLAS task 5445522) now has verdict `independently_supported`. Gaia DR3 `2829307099195717504` (ZTFDR-598208400012345; ATLAS task 5445523) now has verdict `unresolved`. This accounts for the current shift from 5/3/2 to 6/4/0; the dated pre-validation snapshot remains unchanged. The existing after-validation snapshot independently records 6/4 with all ten jobs validated.

## Separate registry-priority cohort

The current canonical registry has **11 `novelty_candidate_ids`**, not ten. Of these, five map to an `independently_supported` queue job and four to an `unresolved` queue job. Two have no ATLAS task: `ZTFDR-482203300018724` fails the current sequential significance threshold; p520 `ZTFDR-841207100003497` remains unresolved and novelty-unchecked because its unrestricted VizieR response was incomplete. These counts are a registry crosswalk, not a queue-state total, novelty-completion count, external-registration count, or human-action count.

The exact recount is reproducible with [`reproduce.py`](reproduce.py). Its output records the queue and registry SHA-256 values and the two completed task verdicts in [`current-count.json`](evidence/current-count.json). The README was updated to p523 and now distinguishes the two cohorts and the historical snapshot from the current queue.

## Limits

This audit verifies administrative states in local project records only. It does not re-evaluate the underlying ZTF or ATLAS light curves, catalogue novelty, source attribution, or whether an object is new. No token or `.env` file was read.
