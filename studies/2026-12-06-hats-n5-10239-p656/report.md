# p656 result: HATS Norder 5 Npix 10239

## Status

Exploratory search completed on 2026-12-06. The committed plan and frozen script preceded the HATS time-series read. The data object was the already verified p655 input; no second download occurred.

## Frozen search and result

The cone centered at (RA, Dec) = (135.0°, −0.35°) has radius 0.25° and lies entirely in `[5,10000,10239]`. This central cone was chosen after p655 showed useful local source density; it is a spatially selected follow-on, not a random or all-sky sample. The frozen selection was r band, `catflags == 0`, HMJD < 61041, at least 100 epochs, and median magnitude 15.5–18.2. The existing `periods2` implementation and alias masks were unchanged. Of 308 eligible curves, the sequential threshold was `log10(FAP) < -13.1230` (unrounded value in the machine-readable summary).

The local Parquet query found 3,781 r-band and 566 g-band sources in the cone. All 308 eligible r-band curves completed the period search. One crossed the threshold: `ZTFDR-415215400005173`, with 358 clean r-band epochs, median r = 17.4854, period 0.317774 d, and `log10(FAP) = -18.744`. Its matched clean g-band series has 311 epochs and period 0.317772 d (`log10(FAP) = -8.398`). The local schedule-alias, brighter-neighbour, and cross-filter period checks did not reject it. The cumulative registry now records 59,011 eligible searches; this is not a unique-source count.

## Interpretation and limits

The object is an unresolved candidate, not an independently supported or new object. Agreement between ZTF r and g is useful local evidence, but both bands come from the survey that selected it. No Gaia source attribution or independent time-series validation has yet been established. Novelty remains `insufficiently_checked`; no VizieR, SIMBAD, VSX, Pan-STARRS, TESS, or ATLAS request was made in this patch run. ATLAS is not requested while the all-catalogue novelty gate is incomplete.

## Reproduction

Run the committed script with the existing DR24 store:

```sh
ULTRA_HATS_DIR=/path/to/hats/ztf_dr24 \
ULTRA_OFFLINE=1 \
systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
  uv run --extra studies python studies/2026-12-06-hats-n5-10239-p656/reproduce.py
```

The plan is [plan.md](plan.md); machine-readable results and per-object triage are in [discovery-summary.json](evidence/discovery-summary.json).
