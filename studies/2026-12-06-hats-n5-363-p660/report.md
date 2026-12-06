# HATS exploratory search p660

## Result

The spatially targeted cone in NESTED pixel `[5,0,363]` searched 229 eligible ZTF r-band curves. Four sources passed the patch threshold `log10(FAP) < -12.999581`; one was rejected by the pre-existing local alias and g-band checks, and three remain scientifically `unresolved`. Their novelty is `insufficiently_checked`, so none is eligible for a new ATLAS request or a claim of being unknown.

| ZTF DR release object | RA (deg) | Dec (deg) | r | r period (d) | r log10(FAP) | g period (d) | g log10(FAP) | Current state |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `ZTFDR-702215300023357` | 70.1156158 | +42.7061996 | 16.5796 | 0.154480 | −168.889 | 0.154480 | −84.936 | unresolved; novelty incomplete |
| `ZTFDR-702215300026204` | 70.0406952 | +42.6211395 | 18.0784 | 0.161547 | −97.589 | 0.161547 | −22.008 | unresolved; novelty incomplete |
| `ZTFDR-1742207300014820` | 70.1156235 | +42.7061958 | 16.5707 | 0.154477 | −16.591 | 0.154480 | −84.936 | unresolved; novelty incomplete |

The first and third identifiers have positions only about 0.03 arcsec apart and periods agreeing to 0.000003 d. They are likely duplicate survey detections of one sky source; they must not be counted as two distinct objects without an identity check. The second source is spatially separate. All three passed the local alias/neighbour/g-band triage encoded by the run. The fourth raw flag, `ZTFDR-702215300024265` (r period 0.332089 d, `log10(FAP)=-17.479`), was rejected for alias/schedule and missing or period-mismatched g-band evidence.

## Frozen plan and scope

The plan and fixed script were committed as `0edd823` before the time-series read. The cone is centered at RA 70.1016°, Dec +42.6500°, radius 0.06°. Geometry-only selection maximized the gap to existing patch boundaries in a 0.02° grid; its best sampled center had about 0.073° to the nearest prior boundary. The center and 72 perimeter samples map to Npix 363, and the registry overlap check with a 0.005° margin is clear. This region is a compact, intentionally targeted sample and is not random or representative of the sky.

## Data and execution

The existing local ZTF DR24 HATS partition was read using the explicit `ULTRA_HATS_DIR`; no data download or external catalogue request occurred. The cone contained 1,103 r-band and 408 g-band rows before eligibility filtering. The locked selection (`filterid=2`, `catflags == 0`, HMJD < 61041, at least 100 clean epochs, median r 15.5–18.2) yielded 229 r-band period searches. At index 660, the sequential threshold was `log10(FAP) < -12.999581`; the cumulative threshold remained `-10.0` after 59,437 searches. Runtime was 705.6 seconds and exit code was 0 under `MemoryMax=8G`, `MemorySwapMax=0`, `CPUQuota=400%`.

## Interpretation and next checks

The two positional groupings provide exploratory ZTF periodic signals, not verified new objects. The first and third IDs should be resolved to one physical source or shown to be distinct before counting. All-catalogue novelty checks were not run because `ULTRA_OFFLINE=1` was predeclared while the VizieR service remained degraded; the records retain `insufficiently_checked`. Independent non-ZTF time-series validation and complete catalogue screening remain outstanding. This patch does not support population-wide claims. Machine-readable details are in `evidence/discovery-summary.json`; candidate state history is in `candidates.json`.
