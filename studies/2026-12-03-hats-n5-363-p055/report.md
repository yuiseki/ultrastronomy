# Patch p055 report

## Search

Patch `hats-n5-363-p055` searched the ZTF DR24 HATS partition `[5, 0, 363]` in a radius of 0.08 degrees centered at `(RA, Dec) = (70.350, +43.200)`. The precommitted selection required `catflags == 0`, at least 100 r-band epochs, and median r magnitude from 15.5 to 18.2. The frozen `periods2` search examined 288 eligible stars. With 26,262 cumulative trials, the sequential patch threshold was approximately `log10(FAP) < -10.9`; three objects crossed it.

Two flags were rejected after live VSX matches within 0.062 and 0.051 arcseconds, respectively. The remaining flag was rejected because its matched g-band period did not agree with the r-band period within the planned tolerance; its external novelty checks were therefore not run. All three objects end in `rejected`, so this patch produced no surviving candidate. Per-object values and state transitions are recorded in `evidence/discovery-summary.json` and `candidates.json`.

## Interpretation and limits

This is a completed negative result for the patch's triage: its three statistical flags were accounted for, with two already represented in VSX and one failing the planned cross-band consistency check. It provides no evidence for a new celestial object. The search covered only the selected stars and period method in this 0.08-degree cone; it does not establish that the region contains no other kinds of unreported objects.
