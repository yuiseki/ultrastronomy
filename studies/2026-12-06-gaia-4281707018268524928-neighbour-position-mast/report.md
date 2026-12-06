# Gaia DR3 neighbour-position check through MAST

## Question

Does Gaia DR3 source `4281707018265731072`, previously measured 4.618 arcsec from target `4281707018268524928`, align with the nearby ZTF source `488212400046505`?

## Method

The committed plan specified one bounded request to the official MAST Gaia DR3 Cone Search endpoint, centered on the existing Gaia target position with a 0.003-degree radius. The response was limited to 256 KiB with a 30-second timeout and no retry. The raw response was not retained; only request metadata, hashes, status, byte count, and parser outcome were stored in `evidence/mast-query.json`.

## Result

MAST returned HTTP 200 and 30,242 bytes. The response was below the size limit, but Astropy's VOTable parser reported `E04`; zero rows were parsed and the two fixed Gaia source IDs were not verified. The query is therefore incomplete. The parser code alone does not identify whether the response was malformed, unsupported, or affected by another issue; no cause is inferred from the available metadata.

## Interpretation and limits

This request provides no Gaia neighbour coordinates and cannot compare its direction with the ZTF source. It establishes neither a match nor a mismatch, and does not resolve blending or variable-source attribution. The target remains scientifically unresolved for this attribution question. No candidate, novelty, external-registration, or human-queue state was changed.

The failure is bounded: this VO Cone Search request was made once, with zero retries. Do not repeat the same endpoint and VOTable method. A separately planned MAST TAP query would be a distinct method and should be attempted only after its exact schema and bounded response format are checked; otherwise the attribution remains unresolved. Gaia DR3 positions are licensed CC BY-NC 3.0 IGO with attribution to ESA, Gaia DPAC; no Gaia rows were retained in this study.

## Reproduction

Run `query.py` only to reproduce the one-request operation; it refuses to overwrite the evidence file. Reproduction contacts MAST and is not an offline calculation.
