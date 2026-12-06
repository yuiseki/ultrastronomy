# Gaia DR3 variability-flag cross-check — result

The single preregistered synchronous TAP request to the ESA Gaia Archive returned HTTP `503` after 1,151 bytes. No CSV was parsed, so no Gaia source flags were obtained and the study is incomplete. No retry or alternate-endpoint request was made within this study.

This result is limited to the tested ESA endpoint and request. It says nothing about the six sources' Gaia variability classifications. Their existing ATLAS support records are unchanged; their novelty remains unresolved under the incomplete VizieR all-catalogue searches. No candidate or registration states changed.

The response body was discarded. Only request metadata, response byte count and hash, and parse outcome are kept in [`evidence/gaia-crosscheck.json`](evidence/gaia-crosscheck.json). Gaia data are CC BY-NC 3.0 IGO; the planned subset would have carried the `ESA, Gaia DPAC` credit line if returned.
