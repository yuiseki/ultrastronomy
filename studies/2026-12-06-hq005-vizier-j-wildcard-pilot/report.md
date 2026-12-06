# Exploratory VizieR `J/*` wildcard pilot for HQ-005

## Outcome

The single planned request to the CfA VizieR `asu-tsv` endpoint returned HTTP 200 with `Content-Type: text/tab-separated-values`, but the response body was empty (0 bytes). The parser therefore had no table or row data to inspect. This is a failed/incomplete response, not a clean zero-match result.

The recorded SHA-256 is the hash of the empty response body. One request was made; there was no retry or endpoint switch. The request metadata and outcome are in [`evidence/request.json`](evidence/request.json). No raw catalogue rows were received or saved.

## Interpretation

This pilot does not establish whether the candidate appears in any `J/*` catalogue. It does not complete the unrestricted VizieR all-catalogue search. HQ-005 remains `independently_supported` scientifically and `insufficiently_checked` for novelty; external registration and human-queue state are unchanged. No ATLAS request or submission was made.

## Reproducibility and limits

The frozen query is in [`plan.md`](plan.md). VizieR's official help documents category wildcards such as `IX/*` and multiple-catalogue queries; see [VizieR catalogue selection help](https://vizier.cds.unistra.fr/vizier/vizHelp/1.htx) and the [ASU query specification](https://vizier.cds.unistra.fr/doc/asu.html). The service's general result format documentation is not proof that this particular request completed. The official [VizieR status page](https://vizier.cds.unistra.fr/) continues to describe degraded Strasbourg access and lists mirrors, while warning that catalogues are not present on every mirror.

The empty response is a negative feasibility result for this one request shape and mirror at the recorded time. It does not support a novelty conclusion. No further calls to this endpoint are planned under this pilot.
