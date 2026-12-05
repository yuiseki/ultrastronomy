# VizieR alternate mirror route check

Plan: [`plan.md`](plan.md), committed and pushed as `8c511bb` before the request. The request was performed once by [`run.py`](run.py); bounded metadata is in [`evidence/attempt.json`](evidence/attempt.json). The response body was not saved.

## Result

The planned global 5-arcsecond HQ-002 request to `vizier.astro.unistra.fr/viz-bin/VizieR` ended with `URLError` after 0.636 seconds. No HTTP status or response body was received (0 bytes). There was no retry or fallback request.

## Interpretation

This mirror route was unreachable from this runtime for this attempt. It does not establish that VizieR as a whole is unavailable, and gives no evidence about catalogued status. HQ-002 remains `insufficiently_checked`; its scientific support and prior candidate record are unchanged. Together with the two recent CDS-host requests, this is another bounded route failure, not an all-catalogue search.

## Next step

Do not repeat these endpoints without a changed network or service condition. A useful alternative is to obtain a catalogue inventory through a documented VizieR TAP asynchronous query, then design a separately committed batched search over the resulting catalogue list. A schema/table inventory alone cannot establish novelty; each relevant catalogue query must complete and be interpreted.
