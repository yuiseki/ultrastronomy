# Related work

Looked at on 2026-11-23. Unless noted, each entry was judged from its search result and repository description, not from its code.

## Communities

- Claudestronomy (https://claudestronomy.com/): grants and a group chat for people using AI agents on public sky data, run by macrogrants. Its page was read in full. It states scientific practices but, on that page, offers no software. ultrastronomy is an attempt at software that enforces those practices. It is independent and not affiliated.
- Zooniverse projects such as Backyard Worlds: people classify by eye on a hosted platform. Different in kind: central platform, human judgement as the instrument.

## Agent skills and tools for astronomy

| Project | What it gives an agent | Difference from this project |
|---|---|---|
| SitianClaw (github.com/Yu-Yang-Li/SitianClaw) | Skills for a supernova-candidate workflow on ZTF, including forced-photometry requests | Workflow skills for one team's pipeline. No plan lock or gates, as far as the description shows |
| starfetch (github.com/starfetch-js/starfetch) | Reproducible access to astronomy catalogues over MCP | Data access. Could become a data source here; not needed for the first mission |
| Astronomy-AI-Toolkit (github.com/rudrathegreat/Astronomy-AI-Toolkit) | Skills and agents for pulsar astronomy | Different domain |
| larun (github.com/Paddy1981/larun) | Transit detection on TESS data with small models | A detection tool, aimed at finding candidates |
| scientific-agent-toolkit, K-Dense scientific-agents | Large general collections of science skills and profiles | Breadth. This project is one mission deep, with enforcement in code |

None of these, as described, makes the agent fix its plan before data, computes the verdict itself, or blocks unverified claims. That is the part built here.

## Reused

- Fink broker REST API (https://doc.ztf.fink-broker.org/): the data source. Used as is.
- The photometric selection of tidal disruption events in van Velzen et al. (2021): the screen's criteria and thresholds.
- Quintin et al. (2026), arXiv:2511.19016, CC BY 4.0: the list of known objects.
- Newcombe (1998): the interval for a difference of proportions.
- The re-science repository: the first run of this screen, and the procedure it came from.
- The structure of GeoAI-master-skills and Geo-Ref-skills: an `AGENTS.md` entry point, skills with scripts and tests, gates that refuse instead of repair, and evals that compare runs with and without the skills.

## Not built, and why

- An astronomy library dependency (astropy, lightkurve): nothing in the first mission needs coordinates, units or FITS.
- An MCP server: the harness is a command-line program any agent can run.
- A leaderboard or points: a run's value is its record, and ranking people invites overclaiming.
- Fetching through other brokers (ALeRCE, Lasair, ANTARES): one source is enough to measure one screen.

## A reported find, and tools for moving objects

Looked at on 2026-12-01.

- Joshua Wolk, "Claude and I Found a Dwarf Planet Candidate", 2026-11-11 (https://www.joshuawolk.com/writing/claude-and-i-found-a-dwarf-planet-candidate). The article was read in full; nothing in it was checked independently. Its author reports a distant minor planet seen in Rubin Observatory data of 2025 and then located in 13 public archive images from 2013 to 2019 (DECam and CFHT), after about 50 billion trial orbits were tested against those archives. He reports a size of about 590 km under an assumed albedo of 0.12, states that an astronomer of Rubin's solar-system team verified the find, and that it is filed with the Minor Planet Center without a designation yet. The contribution he attributes to an AI model is spotting a bug in the orbit code. Not in the article: the observations, the code, the cost, and an estimate of how often chance gives one match among that many trials. The article is published by the group that runs Claudestronomy; ultrastronomy is independent of both. What it changes here: nothing in the missions, and the order of checks it describes is written into `AGENTS.md` and the `ultra-follow-up`, `ultra-prior-work` and `ultra-new-mission` skills.
- ADAM Precovery, Asteroid Institute (https://github.com/B612-Asteroid-Institute/precovery, BSD-3-Clause; methods at https://b612.ai/precovery/methods/). The methods page and the repository README were read; the code was not read or run. Given an orbit and its covariance it propagates to each archived exposure, selects exposures through HEALPix, and accepts a detection within 3 sigma of the prediction, recording a reason for every rejected candidate. Its datasets include ZTF alerts. If a mission on moving objects is ever proposed, this is evaluated before any orbit code is written here.
- adam_core, Asteroid Institute (https://github.com/B612-Asteroid-Institute/adam_core): orbits, observations, coordinates and time handling. Known from its description only; licence and code not read.
- A second candidate dwarf planet, 2026 ED138, announced by Rubin Observatory in 2026: named in a survey report given to this project as a possible target for a recovery experiment. Not checked here, and not to be confused with the object above.

Data access terms of Rubin, the NOIRLab archive and the CADC for this kind of use have not been read.

## Not examined

Whether SitianClaw, larun or the general toolkits contain checks comparable to the gates here. Reading their code is the next step before claiming a difference more strongly than "as described".
