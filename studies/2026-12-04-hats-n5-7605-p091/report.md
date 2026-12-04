# HATS exploration patch p091

## Result

The frozen `periods2` search examined 30 eligible ZTF DR24 light curves in the planned cone. The sequential patch threshold was `log10 FAP < -10.400`; 26 objects crossed it. Local triage rejected all 26 because their periods were within the schedule-alias exclusion. Twenty-two also lacked a matching g-band period or a usable g-band match; this reason overlaps with the alias result. No object remains unresolved in this patch.

The search adds 30 stars to the cumulative total of 34,954. No external catalogue queries or independent-survey validation were needed because no object passed the local checks. The complete per-object evidence is in `evidence/discovery-summary.json`; `candidates.json` preserves the flagged and rejected states.

## Not verified

The 26 locally rejected objects were not checked against external catalogues. No novelty claim is made for them. No object from this patch was independently validated or submitted to a catalogue.
