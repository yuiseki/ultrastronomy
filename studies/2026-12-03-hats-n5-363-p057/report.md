# Patch p057 report

## Search

Patch `hats-n5-363-p057` searched the ZTF DR24 HATS partition `[5, 0, 363]` in a radius of 0.08 degrees centered at `(RA, Dec) = (70.060, +42.800)`. The precommitted selection required `catflags == 0`, at least 100 r-band epochs, and median r magnitude from 15.5 to 18.2. The frozen `periods2` search examined 353 eligible stars. With 26,949 cumulative trials, the sequential patch threshold was `log10(FAP) < -11.0671`; two objects crossed it.

Both flags were rejected in local triage for an alias or schedule risk and an inconsistent g-band period. The candidates file records both transitions and the measured r/g periods; no external catalogue check was performed because neither object passed local triage. No object survived this patch.

## Interpretation and limits

This is a completed negative result for the selected stars and frozen periodic-variable search in this cone. The two statistical flags do not support a new-object claim because both failed the precommitted local checks. The result does not cover other object classes or signals outside the planned search and magnitude limits.
