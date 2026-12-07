# Alias mission, phase 2: final evaluation, report

- Date: 2026-12-07. Plan: `plan-final.md` (committed in `71cd881` before its samples were read; not changed). Methods frozen in `066d7a0` (`design.md`). Script: `final.py` (stages `select`, `run`, `summary`; uses `gaia_alias` and `binomial` unchanged).
- Evidence: `evidence/final-samples.json`, `evidence/final-nulls.jsonl`, `evidence/final-injections.jsonl`, `evidence/final-control.jsonl`, `evidence/final-summary.json`. The committed copies hold the judgements and derived numbers but not Gaia's `SpuriousSignal` values (CC BY-NC 3.0 IGO); full copies are kept under `tmp/cache/`.
- Run: local store only, under the memory and CPU limits; about 50 minutes. Run by a subagent; conditions 1 and 3 recomputed here independently from the evidence with `gaia_alias` (SA 2,844 and SB 2,992 long recoveries of 10,000; b in pooled `possible` 2 and 4).
- Samples as planned, all unused before and disjoint: pooled `constant` 10,000 (with one Gaussian draw each), pooled `possible` 10,000, stratum 01122 `constant` 10,000 and `possible` 7,000 (10,624 were available), 5,000 injection hosts, 2,000 positive-control sources. 29,749 ids excluded (pilot, main, validation, design, candidate neighbourhoods).
- Implementation notes: the three injections of a host (and a source's Gaussian draw) are searched as separate columns of one `best_periods` call; each column is searched on its own, and for the first 20 hosts the results equal separate calls exactly.

## The adoption conditions (alpha = 0.05/3, log10 FAP <= -3)

| Condition | B0 | SA | SB |
|---|---|---|---|
| 1. long recovery, lower bound >= 0.20 | 4 / 10,000; 9.6e-5: fail | 2,844 / 10,000 = 0.284; 0.275: pass | 2,992 / 10,000 = 0.299; 0.290: pass |
| 2. short lost, bound <= 0.02 | (reference) | 0 of 5,000; 8.2e-4: pass | 0; 8.2e-4: pass |
| 3. b, gaussian / constant / possible, bound <= 1e-3 | 0 / 0 / 0 | 0 / 0 / 2; 4.1e-4 / 4.1e-4 / 7.75e-4: pass | 0 / 0 / 4; possible 1.085e-3: fail |
| 4. pooled, P_ref with q <= 1e-3 (>= 100) | 108 | 108: pass | 108: pass |
| 5. stratum 01122, P_ref with q <= 1e-3 (>= 100) | 102 | 102: pass | 102: pass |

SA meets all five conditions; SB fails condition 3 by one event; B0 fails condition 1. Under `plan.md` (phase 3) the rule adopts SA.

- Conditions 4 and 5 are met with the same counts by all three methods: the comb frequencies that SA or SB accept in the nulls matched no reference period. The P_ref that fail (pooled: 4.878, 4.645, 3.188 d; stratum: 3.188, 3.662, 4.430, 4.508, 0.750 d) fail through `possible` light curves off the comb, the same under B0. In this new sample B0 itself reaches only 108 and 102 (111 in the validation): the margin of the T* = -3 rule in region 01122 is small (102 against 100).
- Chance matches split: pooled 109 P_ref pass counting matches only and 111 counting harmonics only; stratum 108 and 107.

## Recovery of injected signals by period

| Period (d) | n | B0 | SA | SB |
|---|---|---|---|---|
| 0.1-0.3 | 1,277 | 0.565 | 0.565 | 0.565 |
| 0.3-1 | 1,355 | 0.534 | 0.534 | 0.534 |
| 1-3 | 1,274 | 0.538 | 0.538 | 0.538 |
| 3-8 | 1,094 | 0.558 | 0.558 | 0.558 |
| 8-20 | 3,699 | 0.001 | 0.324 | 0.340 |
| 20-50 | 3,536 | 0 | 0.217 | 0.229 |
| 50-100 | 2,765 | 0 | 0.318 | 0.335 |

Long-period recovery by amplitude over scatter (SA): 0 below 0.5, 0.003 at 0.5-1, 0.119 at 1-2, 0.414 at 2-4, 0.524 at 4-8, 0.452 above 8. It is limited by the share of hosts whose diagnostics SA accepts (0.597).

## False positives (light curves at or below the threshold and not judged an alias; B0 / SA / SB)

| Set | <= -2 | <= -3 | <= -5 |
|---|---|---|---|
| gaussian (10,000) | 9 / 9 / 9 | 0 / 0 / 0 | 0 / 0 / 0 |
| constant (10,000) | 5 / 6 / 7 | 1 / 1 / 1 | 0 / 0 / 0 |
| possible (10,000) | 126 / 131 / 136 | 43 / 45 / 47 | 4 / 4 / 6 |
| stratum constant (10,000) | 3 / 3 / 3 | 0 / 0 / 0 | 0 / 0 / 0 |
| stratum possible (7,000) | 108 / 115 / 116 | 31 / 34 / 34 | 2 / 2 / 2 |

At <= -3, SA adds to B0 only in `possible` sources (01122 +3, 432 +1, 630 +1); `constant` and Gaussian sets do not change in any region.

## Positive control: real variables with published 8-100 d periods

| Table | n | B0 | SA | SB |
|---|---|---|---|---|
| `VariRotationModulation` | 1,973 | 2 | 30 (1.5 %) | 54 (2.7 %) |
| `VariLongPeriodVariable` | 27 | 0 | 3 | 3 |
| `VariCepheid`, `VariEclipsingBinary` | 0 | | | |

(Match or harmonic of the published period, log10 FAP <= -3, not judged an alias.) Of the 1,973 rotation sources, 164 have such a period at <= -3, almost all on the comb; SA keeps 30. SA accepts the diagnostics of 21 % of control sources, against 59 % of constant hosts. Hash order over the union of tables gave almost only rotation sources (56,038 of 57,621 in the union), so eclipsing binaries and Cepheids are untested.

## What this means

- Safety is shown: SA adds no false positive in `constant` or Gaussian nulls and 2 in 10,000 `possible`, and no chance match with any reference period, pooled or in region 01122.
- Benefit is shown for injected signals (0.284 of all long-period injections, against 0.0004 for B0) but is small on real Gaia rotators (30 of 1,973, against 2). Two readings, not separated by this test: Gaia's diagnostics may be loud for real variables because their real variability itself correlates with the scan geometry or with the image parameters, so SA rejects real signals; or many of Gaia's published rotation periods on the comb are themselves scanning-law signals, so rejecting them is right. The injected-signal recovery of SA is an upper estimate of its recovery of real long periods.
- The plan's adoption rule selects SA. The positive control was "reported, not tested" in the plan, and it does not change that outcome; it limits what may be claimed for SA: no more false positives or chance matches than the baseline, and long periods recovered when the source's Gaia diagnostics are quiet.

Credit: ESA/Gaia/DPAC; Gaia Collaboration et al. (2016b, 2026b).

## Decision (2026-12-07, by the maintainer)

- Recorded as a successful result: SA met every one of the five adoption conditions fixed in advance. The plan and the results are not changed.
- Formal adoption as the rule for counting a Gaia period as independent support is deferred. Reason: in the injection test each host keeps the `SpuriousSignal` diagnostics computed from its light curve before injection, so the test cannot reproduce how a real variable signal and Gaia's diagnostics interact. External validity on real variables is to be checked first (`studies/2026-12-07-gaia-dr4-alias-external-validity/`). This is not a rejection of SA.
- Until then: SA may be used for exploratory candidate extraction; no scientific support state is promoted on the strength of an SA-accepted Gaia period; for support, the validated rule with B0 (`report-validation.md`) stays in force.
