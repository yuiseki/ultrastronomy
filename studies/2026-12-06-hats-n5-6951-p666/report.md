# Exploratory discovery result: HATS patch p666

The preregistered 0.16° cone centered at RA 177.50°, Dec +11.50° in HATS NESTED pixel `[5,0,6951]` contained 488 r-band and 61 g-band light curves. The frozen selection left 34 eligible r-band curves. At the sequential threshold `log10(FAP) < −12.177775`, one source passed and also passed the existing local alias, brighter-neighbour and g-band triage:

| ZTF DR24 source | RA (deg) | Dec (deg) | r median | r/g points | r period (d) | g period (d) | log10(FAP), r/g | State |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `ZTFDR-524208100000543` | 177.4467468 | +11.6141768 | 16.6507 | 376 / 367 | 0.365138 | 0.365144 | −64.444 / −64.668 | unresolved; novelty unchecked |

The same-period r/g detections are both from ZTF and are not independent validation. `ULTRA_OFFLINE=1` prevented catalogue requests; VSX, SIMBAD and complete unrestricted VizieR novelty checks were not performed. No Gaia DR3 counterpart, ATLAS request, external registration, or independent light curve is established by this patch. This is a prioritized candidate lead, **not an unknown-object discovery**. It does not count toward the goal of five unknown discoveries.

The cone was geometry-selected, not random. The period search is under its white-noise model; the formal FAP is not a calibrated probability for real HATS data. The patch adds 34 eligible searches to the registry (59,799 total across 665 completed patches; p665 itself failed before reading any time series and was not a statistical trial). Runtime was 23.77 s, exit code 0, under the recorded 8 GiB / 400% CPU limit.

The plan and fixed script were committed before reading this cone. See `plan.md`, `evidence/discovery-summary.json`, and `candidates.json`; the latter passes `uv run ultra candidates`. A separate preregistered catalogue and independent-data follow-up is required before the candidate can advance.
