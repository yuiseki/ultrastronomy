# Glossary, in everyday words

Use the right-hand column when you talk to the person. Use the left-hand word only if they will meet it in the report, and then give both.

## The run

| Term | In everyday words |
|---|---|
| Run | One go: a plan, a download, a calculation and a report, kept together in one folder |
| Mission | The question a run works on, with its list of known objects and its fixed search |
| Plan | What will be compared and what result would count, written down before any data is seen |
| Lock | A fingerprint of the plan and of the program, taken before the download, so that a later change shows |
| Seed | A number you pick that decides which part of the archive this run looks at. A different number looks somewhere else |
| Known objects, positives | Objects astronomers have already identified. The search is tested on whether it picks them out |
| Background, stratum | Everything else: other objects from the same archive, in named groups, to see how much the search flags when it should not |
| Recall | Of the known objects, the share the search picked out |
| Flagged, passed | The search marked this object. It says nothing about what the object is |
| Threshold | How strict the search is. Stricter marks fewer objects on both sides |
| Verdict | What the rule fixed in the plan says about the numbers: supported, rejected or undecided |
| 95% interval | The range the true share plausibly lies in, given how few objects were counted. Wide ranges mean few objects |
| Injection | A test with artificial signals added to the data, to see how faint a signal the search can still pick up |
| Gates | Checks the program runs on the finished record: it recomputes every number and compares |
| Record | The files of a run that are shared, without the raw data: anyone can download the data again and recompute |
| Measured, inferred, not verified | What the program computed; what the agent reads into it; what nobody checked |

## The sky

| Term | In everyday words |
|---|---|
| ZTF | The Zwicky Transient Facility: a camera on a telescope in California that photographs the whole northern sky every few nights and publishes the measurements |
| Fink | A service that sorts the nightly stream of changes ZTF reports and makes it searchable |
| IRSA | The archive that serves ZTF's brightness measurements of each star over the years |
| VSX | The AAVSO's index of known variable stars, kept up by volunteers and moderators |
| Alert | A note that something at one spot of the sky got brighter or fainter than in an older picture |
| Light curve | The brightness of one object measured again and again over time |
| Magnitude | Astronomers' scale of brightness. It runs backwards: a smaller number is brighter. One magnitude is a factor of about 2.5 |
| Transient | Something that appears or brightens and then fades: an exploding star, a flare |
| Nuclear transient | A flare at the very centre of a galaxy |
| Tidal disruption event | A star torn apart by the black hole at the centre of a galaxy. Rare, and hard to tell from other flares without more observations |
| Active galaxy, QSO, Seyfert | A galaxy whose central black hole is feeding and flickers all the time. The usual thing a central flare gets confused with |
| Supernova | An exploding star |
| Variable star | A star whose brightness changes |
| Period | For a star that varies regularly, the time one full cycle takes |
| Eclipsing binary | Two stars orbiting each other that pass in front of one another, so the light dips twice per orbit |
| Periodogram, period search | Trying many possible cycle lengths and asking which one fits the measurements best |
| False-alarm probability | The program's estimate of how likely random scatter alone would look this regular. For real telescope data it is too optimistic |
| Alias | A false cycle length that appears because the telescope only observes at night, once a day |
| Spectrum | The light of an object spread into its colours. It is what tells astronomers what an object is, and a run never has one |

## Words not to use for anything a run produced

Candidate, discovery, detection of, confirmed, new, first, consistent with being. See the wording section of the `ultra-report` skill for why.
