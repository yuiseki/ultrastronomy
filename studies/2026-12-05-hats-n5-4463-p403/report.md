# Exploratory HATS patch p403

**Outcome:** one candidate remains unresolved. Its novelty and independent support are not established.

The plan and unchanged p402-derived search script were committed as `97dce91` before the p403 target light curves were read. The planned default data path was absent, so the first invocation stopped before opening the partition. A previous runner configuration in `.git` specified `ULTRA_HATS_DIR=/home/yuiseki/Workspaces/tmp/_datasets/ultrastronomy/hats/ztf_dr24`; using that recorded location, the run completed with exit code 0. No files were searched outside the recorded data location and no data were downloaded. The input manifest records the partition-relative path, size and SHA-256.

The 0.16° cone at RA 28.900000°, Dec +3.478030° contained 1,083 r-band and 205 g-band light curves. Fifty-six r-band objects met the frozen quality and magnitude cuts. The p403 sequential threshold was `log10 FAP < -11.9599`; two objects passed it, and both also passed the current cumulative threshold.

- `ZTFDR-450205300018923` was rejected at local triage: its r-band period was 2.960938 d (`log10 FAP=-12.593`), while its g-band best period was 0.316974 d (`log10 FAP=-0.826`), so the bands did not match.
- `ZTFDR-450205300001140` remains `unresolved`: its r-band period was 0.397781 d (`log10 FAP=-28.502`), with a matching g-band period of 0.397763 d (`log10 FAP=-12.045`). Local alias, brighter-neighbour and g-band checks did not reject it. The nearest Gaia DR3 row was source `2512639538418479616` at 0.096 arcsec. Live VSX and SIMBAD returned no nearby rows. The selected VizieR checks had no variable-catalogue match, but one Gaia variable-model query returned an error and the unrestricted 5-arcsec all-catalogue inventory did not complete. The novelty state therefore remains `insufficiently_checked`; no ATLAS request was made. Pan-STARRS mean photometry was retrieved, but no independent time-series validation was performed.

The two sequential flags among 56 searches produced one local rejection and one unresolved object. The patch took 395.83 s (0.141 eligible searches/s); it produced zero candidates with completed novelty checks, zero independently supported objects and zero externally confirmed objects. The very small white-noise FAP is a search statistic, not an empirical calibration or evidence of novelty.

The initial environment-path failure and the successful checkpoint resume are execution history, not separate scientific results. No previous patch record was changed.
