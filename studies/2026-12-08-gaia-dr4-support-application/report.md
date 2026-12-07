# Applying the validated Gaia DR4 support rule to the exploration candidates: report

- Date: 2026-12-08. Plan: `plan.md` (`6079bd0`, committed before application). Script: `apply.py`. Evidence: `evidence/application.json` (per object, each of the five conditions and the result). States: `candidates.json` (`uv run ultra candidates` reports `ok`).
- Exploratory, as the plan says: the candidates' Gaia periods were read before the rule was fixed (on nulls only). An exploratory `independently_supported` calls for a confirmatory check; it does not replace one.
- No new data read.

## Result

| | objects |
|---|---|
| physical objects | 110 |
| meet all five conditions | 17 |
| do not | 92 |
| not applicable (no position) | 1 (`ZTFDR-415210200007574`) |

Of the 17, two were already `independently_supported` (HQ-001 `ZTFDR-430213200005392`; the p146 target `ZTFDR-488212400034592`, Gaia DR3 4281707018268524928) and keep that state; Gaia DR4 is added as a further independent survey. Fifteen move from `unresolved` to `independently_supported`:

| ZTF id | ZTF P_ref (d) | Gaia G period (d) | log10 FAP |
|---|---|---|---|
| ZTFDR-482204400027539 | 0.260163 | 0.260165 | -9.77 |
| ZTFDR-488212100018457 | 1.723534 | 1.723889 | -4.86 |
| ZTFDR-488212400007436 | 8.016741 | 8.01186 | -6.42 |
| ZTFDR-524208100000543 | 0.365138 | 0.365148 | -6.07 |
| ZTFDR-702211200046320 | 0.888228 | 0.888206 | -4.47 |
| ZTFDR-702214200010210 | 0.284734 | 0.284737 | -6.40 |
| ZTFDR-702215100020399 | 0.132115 | 0.132112 | -5.67 |
| ZTFDR-702215300005845 | 0.265788 | 0.265798 | -3.09 |
| ZTFDR-702215300007015 | 1.544855 | 1.544766 | -3.97 |
| ZTFDR-702215300026204 | 0.161547 | 0.16155 | -8.34 |
| ZTFDR-702215400005503 | 1.147295 | 1.147469 | -3.07 |
| ZTFDR-743203400012859 | 0.549485 | 0.549465 | -5.75 |
| ZTFDR-743203400026085 | 4.287245 | 4.288669 | -5.14 |
| ZTFDR-743203400033422 | 0.698681 | 0.698641 | -3.13 |
| ZTFDR-841207100003497 | 1.343928 | 1.343917 | -4.41 |

All are matches of P_ref (no harmonic), off the precession comb, with the period shown by the primary only within 5". Several sit just past the threshold (-3.07, -3.09, -3.13); they meet the rule as fixed, and their margin is small.

The 92 that do not meet the rule keep their state: 63 have no Gaia period matching P_ref, 27 match but at log10 FAP above -3 or on the comb, 2 have too few G points. A Gaia non-match is not evidence against the ZTF period.

## What did not change

Novelty: unchanged; 106 of the 109 counterparts are flagged `VARIABLE` by Gaia DR4 and several of the fifteen are catalogued (for example `ZTFDR-702211200046320` and `ZTFDR-702215300026204` are listed as eclipsing binaries). Independent support is not novelty. External registration: unchanged; nothing submitted. `HUMAN_QUEUE.md`: no object in it changed state.

Credit: ESA/Gaia/DPAC.
