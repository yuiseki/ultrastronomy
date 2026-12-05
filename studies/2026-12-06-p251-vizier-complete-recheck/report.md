# Bounded VizieR all-catalogue completion recheck: result

## Outcome

The planned request to `https://vizier.cds.unistra.fr/viz-bin/votable` returned HTTP 404 before any VOTable body was received. No catalogue query result was produced; the search is incomplete and provides no novelty evidence. The bounded execution used the planned 60-second and 20-MiB limits. No retry was made under this plan.

The compact record in `evidence/recheck.json` retains the failed endpoint, request parameters, timestamp, status/error, and empty-response indicators. No response body or catalogue data was saved. The existing p251 candidate remains `insufficiently_checked` for novelty, and its previous study and history are unchanged.

The official VizieR help describes `-out.max` as the maximum tuple count and lists the VOTable query endpoint as `/viz-bin/votable`; the endpoint nevertheless returned 404 in this execution. A different, previously responding mirror and the documented maximum-output parameter require a separately preregistered query before any additional request.
