# Exploratory HATS patch p673 result

The preregistered 0.28° cone centered at RA 158.10°, Dec +10.50° in local HATS NESTED pixel `[5,0,6896]` contained 2,760 r-band and 606 g-band rows. The locked clean-r selection yielded 173 eligible curves. Two crossed the unchanged sequential threshold `log10(FAP) < −12.893430` (k=672, n=173); both were rejected by the pre-existing alias/schedule triage:

| ZTF DR24 object | r period (d) | r log10(FAP) | g period (d) | Triage result |
|---|---:|---:|---:|---|
| `ZTFDR-521206300002437` | 0.123968 | −73.832 | 0.123968 | Alias/schedule rejection |
| `ZTFDR-521206300002570` | 0.169691 | −57.430 | 0.169692 | Alias/schedule rejection |

Both have close matching periods in clean g-band curves, but the registered schedule/alias screen rejects them. This is a local screen result, not evidence that either source is or is not astrophysically variable. No external catalogue or independent-survey requests were made (`ULTRA_OFFLINE=1`); novelty and external registration were not assessed. No candidates remain from this patch.

The run took 97.7 s inside the required 8 GiB / 400% CPU scope and read only the existing local partition. The canonical registry now records 60,920 eligible light-curve searches over 672 completed patches; unique-source counts are not stored. The cone was adaptively selected from registry geometry and is not a random sky sample. This result does not calibrate the FAP or generalize to the sky. No discovery claim follows.

The fixed plan and script were committed before the time-series read as `e1bbd6a`. Compact results are in `evidence/discovery-summary.json` and `candidates.json`; raw light curves are not stored in Git.
