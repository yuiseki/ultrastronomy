# HATS exploration patch p084

## Result

The frozen `periods2` search examined 85 eligible ZTF DR24 light curves in the planned cone. Two objects crossed the sequential threshold (`log10 FAP < -10.7831`) and passed the local r/g-band period checks. Neither has been independently validated.

- `ZTFDR-482204400002912`: r period 12.372347 d (`log10 FAP = -20.468`), g period 12.365764 d (`-12.023`). VSX and SIMBAD cone queries returned no entries. The targeted Arévalo et al. 2026 catalogue query classifies it as `Periodic-other` with probability 0.687; it is deprioritized for novelty. The unrestricted VizieR inventory was incomplete (22 tables).
- `ZTFDR-482204400027539`: r period 0.260163 d (`-14.954`), g period 0.260167 d (`-34.896`). VSX and SIMBAD cone queries returned no entries. The unrestricted VizieR inventory was incomplete (18 tables), so novelty remains `insufficiently_checked`.

This patch adds 85 searched stars, bringing the exploration total to 33,818. Counts, periods and catalogue-query evidence are in `evidence/discovery-summary.json`; the candidate states are recorded in `candidates.json`.

## Not verified

The VizieR all-catalogue inventories did not complete for either object. No claim that either object is new is supported. Independent non-ZTF time-series validation was not performed, and neither object is described as discovered or confirmed.
