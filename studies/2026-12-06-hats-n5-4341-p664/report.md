# Exploratory discovery result: `hats-n5-4341-p664`

This geometry-selected exploratory cone used the already downloaded ZTF DR24 HATS lightcurve partition `[5,0,4341]`, centered at RA=4.22°, Dec=−3.60°, radius 0.08°. The center was chosen by a 0.02° grid search for maximum angular clearance from the 64 registry cones in this partition; the nearest registered center was 0.274187° away, and the planned 0.005° buffer overlap check was clear. This is not a random sample of the sky.

With the frozen `periods2` search and the existing `catflags == 0`, r=[15.5,18.2], at least 100-epoch selection, the cone contained 113 r-band and 26 g-band sources before eligibility cuts. Only 2 r-band curves were eligible. Both were searched; none crossed the sequential patch threshold (`log10 FAP < -10.9460`), so there were no flags, rejects, or surviving unresolved candidates. No external catalogue or ATLAS request was made.

The cone completed in 1.67 seconds. The result is a narrow negative finding: it does not constrain other regions or the broader variable-star population. The low eligible count also shows that maximizing geometric clearance alone can select an unproductive edge area; future patch choice should weigh expected eligible density using already available metadata, without reading candidate time series before the next plan is committed.

The plan and fixed script were committed as `9d012d6` before reading the cone's light curves. The registry and ledger record this completed patch; cumulative total is now 59,765 eligible searches over 664 patches. Machine output is in `evidence/discovery-summary.json` and `evidence/checkpoint.json`; candidate list is empty.
