# HATS exploration patch p090

## Result

The frozen `periods2` search examined 182 eligible ZTF DR24 light curves in the planned cone. The sequential patch threshold was `log10 FAP < -11.173`; 176 objects crossed it. Local triage rejected all 176: 175 had a period within the schedule-alias exclusion, 169 lacked a matching g-band period (or a usable g-band match), and 3 had a brighter ZTF neighbour within 5 arcseconds. These reason counts overlap. No object remains unresolved in this patch.

The search adds 182 stars to the cumulative total of 34,924. No external catalogue queries or independent-survey validation were needed because no object passed the local checks. The complete per-object evidence is in `evidence/discovery-summary.json`; `candidates.json` preserves the flagged and rejected states.

## Not verified

The 176 locally rejected objects were not checked against external catalogues. No novelty claim is made for them. No object from this patch was independently validated or submitted to a catalogue.
