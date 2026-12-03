# HATS exploration patch p071

## Result

The search covered the ZTF DR24 HATS partition `[5, 0, 363]` in a `0.06°` cone centered at `(71.400°, +44.200°)`. Of 1,356 r-band and 415 g-band light curves in the cone, 233 r-band objects met the predeclared quality, epoch, and magnitude cuts. The frozen `periods2` search completed all 233 objects in 1,292.07 seconds. The sequential threshold was `log10(FAP) < -11.075946766176362`; cumulative searched count is 31,953.

Seven objects crossed the statistical threshold. Six were rejected by the predeclared triage: four schedule aliases (including two nearly coincident ZTF light-curve identifiers at the same sky position), and two objects with live VSX matches. One object remains unresolved:

| Gaia DR3 source | ZTF DR24 r light curve | Period | `log10(FAP)` | Evidence and state |
|---|---|---:|---:|---|
| `204854826030297472` | `ZTFDR-702215100035173` | 0.284704 d | -15.267 | `unresolved`; novelty is `insufficiently_checked` |

The Gaia DR3 source is 0.096 arcseconds from the ZTF position. Its r-band light curve has 898 measurements and median magnitude 17.2162. The matched g-band light curve has 496 measurements and a period of 0.284702 d, but its `log10(FAP)` is only -1.685; period agreement alone does not establish an independent detection. Pan-STARRS1 returned one mean-catalogue detection with only a g-band magnitude, so it supplies no time-series validation.

Live VSX returned one object 52.259 arcseconds away, outside the positional match radius; SIMBAD returned no match within 15 arcseconds. These checks do not establish novelty. The unrestricted 5-arcsecond VizieR all-catalogue inventory was incomplete (`complete=false`, no catalogue inventory). The selected-table queries also had a VizieR database error for `I/358/vrmod`. Therefore the novelty state remains `insufficiently_checked`, and no ATLAS request was made. No independent-survey time series was analysed, so scientific support remains unresolved.

## Reproduction and limits

Run `uv run --extra studies python studies/2026-12-04-hats-n5-363-p071/reproduce.py` with the HATS store configured. The committed `discovery-summary.json` contains the computed search and triage results. `candidates.json` records all seven flags and their state transitions; `uv run ultra candidates studies/2026-12-04-hats-n5-363-p071/candidates.json` reports `ok`.

The result is a search flag and an unresolved object, not a finding of a new or confirmed variable star. The next useful step is to complete an unrestricted VizieR inventory and, if it clears novelty, plan independent time-series validation before reading that data.
