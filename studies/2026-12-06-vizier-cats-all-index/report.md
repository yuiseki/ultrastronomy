# VizieR static `cats.all` index check

**Result: incomplete.** The one planned HTTPS GET to `https://cdsarc.cds.unistra.fr/ftp/cats/cats.all` returned HTTP 404 after 4,245 bytes (`text/html`). SHA-256: `10b6025426e910d150fa54bee993054e3198ce86a769bc77f7b692d68ce002a1`. The response body was not retained; no catalogue identifiers or titles were parsed. No retry, redirect follow-up, mirror, or alternate URL was used.

The result establishes only that this exact path did not serve the index in this request. It does not show that `cats.all` is absent from CDS, that VizieR itself is unavailable, or that any candidate is absent from a catalogue. The two earlier metadata routes timed out; this static archive path is a separate route but was not usable as tested. Candidate all-catalogue searches remain incomplete and no novelty or candidate state changed.

Evidence: `evidence/index-attempt.json`. The one-request plan and parser are `plan.md` and `run.py`; the response content was intentionally not saved in accordance with the metadata restrictions in `docs/data-terms.md`.
