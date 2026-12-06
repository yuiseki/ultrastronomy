# Exploratory discovery result: HATS patch p667

## Result

The preregistered 0.16° cone centered at RA 176.20°, Dec +10.95° in HATS NESTED pixel `[5,0,6951]` contained 716 r-band and 90 g-band catalogue rows. The frozen filters yielded 34 eligible r-band curves. At the sequential threshold `log10(FAP) < −12.179079` (k=666, n=34), no source was flagged. There were no local alias, blend or g-band candidate checks to perform. No external catalogue or follow-up request was made (`ULTRA_OFFLINE=1`).

This negative result adds 34 eligible searches to the cumulative registry total of 59,833 across 666 completed patches. Runtime was 24.76 s under the 8 GiB / 400% CPU scope. The 0.05° geometry grid selected a high-clearance position using registry geometry only; the exact HATS partition existed before the plan, and no time-series content was used to select the cone. This targeted location and one null patch do not estimate broader candidate yield.

## Reproduction and limits

The plan and fixed script were pushed as `80b0407` before the HATS read. The script differs from the p666 version only in patch id and cone center; `periods2`, filters and triage are unchanged. The machine-readable summary and checkpoint are in `evidence/`. No raw HATS data are stored in Git. This is a null search result, not evidence that the wider pixel or sky contains no variables.
