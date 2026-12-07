# External validity of SA on real variables: report

- Date: 2026-12-07. Plan: `plan.md` (committed in `e23ad5d` before any light curve was read; not changed). Scripts: `controls.py` (ZTF only), `evaluate.py`. Evidence: `evidence/controls.jsonl`, `evidence/evaluation.jsonl`, `evidence/summary.json` (ZTF values, ids, judgements and derived numbers; no Gaia catalogue values, which stay under `tmp/cache/`).
- Run by a subagent, about 31 minutes, local stores only, under the memory and CPU limits. The Gaia results of two controls were recomputed here from the store and agree (14.338293 d, log10 FAP -4.778; 12.616863 d, -8.813; both on the comb).

## Result: the plan could not reach its sample; E1 and E2 are not evaluable

| Stage (200,000 r light curves screened, the cap; pool 645,967) | Stopped |
|---|---|
| Screen: band peak log10 FAP above -10 | 177,067 |
| Screen not evaluable (fewer than 50 clean rows) | 21,394 |
| Full r search: best period outside 8-100 d or FAP above -10 | 1,303 |
| Half-split persistence | 208 |
| No g light curve with 50 rows within 1.5" | 6 |
| g period fails | 19 |
| Established | 3 |

All three have a usable Gaia counterpart: N = 3 controls, against the 1,500 aimed at and the 100 (E1) and 300 (E2) the conditions need. E1 (SA keeps 1 of 2 real re-detections on the comb) and E2 (SA recovers 1 of 3) are not evaluable, and by the plan not met. SA's formal adoption stays deferred.

| ZTF object | P_ZTF (d) | Gaia G best period | Outcome |
|---|---|---|---|
| 521206200005204 | 14.599 | 7.813 d, log10 FAP -1.56 | not re-detected |
| 702214200019431 | 14.345 | 14.338 d, -4.78, on the comb | SA and SB keep it |
| 841207400000543 | 12.549 | 12.617 d, -8.81, on the comb | SA rejects (`phot_g_scanangle_sig24` 4 to 7.2), SB keeps |

Three cases are anecdotes, not a measurement. They show that the second outcome reading of `alias-judgement/report-final.md` happens on real stars: a real ZTF period, re-detected by Gaia on the comb, can be rejected by SA.

## Why so few: a design error of the plan

The establishment chain was not tried on a small sample before the target of 1,500 was set; its yield is about 1.5 per 100,000 light curves. Most screen passes (1,303 of 1,538) fail the full search because the global best period is short: in an exploratory look at the first 10,000 ranks (`tmp/cache/`, not part of the plan), all 67 such cases had their best period at 0.1 to 0.5 d (log10 FAP near -25), the band peak being leakage or a trend of a short-period variable. Requiring the global best period of the full range to lie in 8 to 100 d, in both bands and in both halves, removes almost every long-period variable that is not a pure sinusoid dominating its light curve. A new plan needs another control definition (a band-restricted establishment that does not require the long period to be the global maximum, or catalogued long-period variables with periods from a survey other than Gaia) and a measured yield before its sample size is fixed.

## Re-analysis of the alias final evaluation's intervals (`plan.md`, section 4)

Bootstrap over hosts for conditions 1 and 2 (two long and one short injection per host) and over regions for conditions 3 to 5; 10,000 resamples. The recorded result stands.

| Condition | SA | SB |
|---|---|---|
| 1. long recovery, lower bound >= 0.20 | Clopper-Pearson 0.2748; host bootstrap 0.2756 (5th percentile), 0.2731 (at alpha 0.05/3): holds | 0.2895; 0.2904, 0.2878: holds |
| 2. short loss | 0 events: holds | holds |
| 3. pooled `possible` added false positives, upper <= 1e-3 | 2 events; 7.75e-4; region bootstrap 5.4e-4 at alpha 0.05/3: holds | 4 events; 1.085e-3; 1.017e-3: still fails |

Injecting several signals into one host did not make the Clopper-Pearson bounds of conditions 1 and 2 optimistic (the host bootstrap gives nearly the same bound). For conditions 3 to 5 the bootstrap is not a check: it returns 0 where no events occurred, and stratum 01122 is a single region (one cluster). The Clopper-Pearson bounds remain the ones that count there.

## State

SA: success of the five pre-set conditions recorded; formal adoption deferred; exploratory use allowed; no support state promoted on it. No candidate was re-judged.

Credit: ZTF (Caltech/IPAC); ESA/Gaia/DPAC; Gaia Collaboration et al. (2016b, 2026b).

## Yield pilot for a redesign (exploratory, ZTF only, after this report)

`pilot_yield_v2.py` (output under `tmp/cache/`, not committed; no Gaia data read): first 50,000 r light curves by `sha256("extval2-pilot:" + objectid)`, with a prewhitened establishment (a short-period best signal and its first harmonic are subtracted before the 8-100 d band search; r and g agree within 1 %, both log10 FAP <= -10, half-split persistence). 394 pass the screen, 61 keep a band signal at <= -10 in r after the full search and prewhitening, 3 in g, 2 agree and persist: 4 per 100,000, about 26 over the whole local pool. Most band power of short-period variables disappears once their main signal is removed, and g loses most of the rest. Local ZTF light curves cannot supply the 300 controls E2 needs under either definition; a control set needs periods from another source.
